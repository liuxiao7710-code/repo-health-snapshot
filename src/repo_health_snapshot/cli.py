from __future__ import annotations

import argparse
import json
import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


DEFAULT_IGNORE_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "venv",
}


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    weight: int
    detail: str


@dataclass(frozen=True)
class Snapshot:
    path: str
    score: int
    max_score: int
    file_count: int
    todo_count: int
    checks: list[Check]


def iter_repo_files(root: Path, ignored_dirs: Iterable[str] | None = None) -> Iterable[Path]:
    ignore_set = {name.lower() for name in (ignored_dirs or DEFAULT_IGNORE_DIRS)}
    for current, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name.lower() not in ignore_set]
        current_path = Path(current)
        for filename in filenames:
            yield current_path / filename


def has_named_file(root: Path, names: Iterable[str]) -> bool:
    wanted = {name.lower() for name in names}
    return any(child.is_file() and child.name.lower() in wanted for child in root.iterdir())


def has_prefixed_file(root: Path, prefixes: Iterable[str]) -> bool:
    wanted = tuple(prefix.lower() for prefix in prefixes)
    return any(child.is_file() and child.name.lower().startswith(wanted) for child in root.iterdir())


def count_todos(files: Iterable[Path]) -> int:
    pattern = re.compile(r"\b(TODO|FIXME)\b", re.IGNORECASE)
    count = 0
    for path in files:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        count += len(pattern.findall(text))
    return count


def has_ci(root: Path) -> bool:
    github = root / ".github" / "workflows"
    if github.exists():
        if any(path.suffix.lower() in {".yml", ".yaml"} for path in github.iterdir() if path.is_file()):
            return True
    return (root / ".gitlab-ci.yml").is_file() or (root / "azure-pipelines.yml").is_file()


def has_tests(root: Path, files: list[Path]) -> bool:
    if (root / "tests").is_dir() or (root / "test").is_dir():
        return True
    test_patterns = (
        re.compile(r"(^|[/\\])test_[^/\\]+\.py$", re.IGNORECASE),
        re.compile(r"(^|[/\\])[^/\\]+(_test|\.test|\.spec)\.(js|ts|jsx|tsx)$", re.IGNORECASE),
        re.compile(r"(^|[/\\])[^/\\]+_test\.go$", re.IGNORECASE),
    )
    return any(any(pattern.search(str(path)) for pattern in test_patterns) for path in files)


def analyze_repo(path: str | Path, extra_ignore_dirs: Iterable[str] | None = None) -> Snapshot:
    root = Path(path).resolve()
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"Repository path does not exist or is not a directory: {root}")

    ignored_dirs = set(DEFAULT_IGNORE_DIRS)
    ignored_dirs.update(extra_ignore_dirs or [])
    files = list(iter_repo_files(root, ignored_dirs))
    todo_total = count_todos(files)

    metadata_files = ["pyproject.toml", "package.json", "cargo.toml", "go.mod", "pom.xml", "composer.json"]
    checks = [
        Check("README present", has_prefixed_file(root, ["readme"]), 15, "Add a clear README with install and usage examples."),
        Check("License present", has_named_file(root, ["license", "license.md", "copying"]), 15, "Add an OSI-approved license file."),
        Check("Package metadata present", has_named_file(root, metadata_files), 10, "Add project metadata for your ecosystem."),
        Check("CI configured", has_ci(root), 10, "Add a GitHub Actions, GitLab CI, or Azure Pipelines workflow."),
        Check("Tests present", has_tests(root, files), 15, "Add automated tests or a tests directory."),
        Check("Contributing guide present", has_named_file(root, ["contributing.md"]) or (root / ".github" / "CONTRIBUTING.md").is_file(), 10, "Add CONTRIBUTING.md so new contributors can start quickly."),
        Check("Security policy present", has_named_file(root, ["security.md"]) or (root / ".github" / "SECURITY.md").is_file(), 10, "Add SECURITY.md with vulnerability reporting instructions."),
        Check("Changelog present", has_named_file(root, ["changelog.md", "changes.md", "history.md"]), 5, "Add a changelog or release history."),
        Check("Gitignore present", (root / ".gitignore").is_file(), 5, "Add .gitignore for generated files."),
        Check("TODO debt under threshold", todo_total <= 20, 5, "Reduce TODO/FIXME markers or convert them into tracked issues."),
    ]

    score = sum(check.weight for check in checks if check.passed)
    max_score = sum(check.weight for check in checks)
    return Snapshot(
        path=str(root),
        score=score,
        max_score=max_score,
        file_count=len(files),
        todo_count=todo_total,
        checks=checks,
    )


def render_markdown(snapshot: Snapshot) -> str:
    passing = [check for check in snapshot.checks if check.passed]
    failing = [check for check in snapshot.checks if not check.passed]
    lines = [
        "# Repository Health Snapshot",
        "",
        f"Path: `{snapshot.path}`",
        f"Score: {snapshot.score}/{snapshot.max_score}",
        f"Files scanned: {snapshot.file_count}",
        f"TODO/FIXME markers: {snapshot.todo_count}",
        "",
        "## Passing Checks",
    ]
    lines.extend(f"- {check.name} (+{check.weight})" for check in passing)
    lines.extend(["", "## Attention Needed"])
    if failing:
        lines.extend(f"- {check.name}: {check.detail}" for check in failing)
    else:
        lines.append("- No missing checks.")
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Summarize open source repository maintenance health.")
    parser.add_argument("path", nargs="?", default=".", help="Repository path to scan.")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format.")
    parser.add_argument("--fail-under", type=int, default=None, help="Exit with status 2 when score is below this value.")
    parser.add_argument("--ignore-dir", action="append", default=[], help="Additional directory name to ignore. May be used more than once.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    snapshot = analyze_repo(args.path, args.ignore_dir)
    if args.format == "json":
        print(json.dumps(asdict(snapshot), indent=2))
    else:
        print(render_markdown(snapshot), end="")

    if args.fail_under is not None and snapshot.score < args.fail_under:
        return 2
    return 0
