from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from repo_health_snapshot.cli import analyze_repo, main, render_markdown


class RepoHealthSnapshotTests(unittest.TestCase):
    def test_scores_repository_with_expected_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "README.md").write_text("# Example\n", encoding="utf-8")
            (root / "LICENSE").write_text("MIT\n", encoding="utf-8")
            (root / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
            (root / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_example.py").write_text("def test_x(): pass\n", encoding="utf-8")
            (root / ".github" / "workflows").mkdir(parents=True)
            (root / ".github" / "workflows" / "ci.yml").write_text("name: CI\n", encoding="utf-8")

            snapshot = analyze_repo(root)

            self.assertGreaterEqual(snapshot.score, 75)
            self.assertEqual(snapshot.todo_count, 0)
            self.assertIn("README present", {check.name for check in snapshot.checks if check.passed})

    def test_markdown_lists_attention_needed(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "README.md").write_text("# Example\n", encoding="utf-8")

            markdown = render_markdown(analyze_repo(root))

            self.assertIn("Repository Health Snapshot", markdown)
            self.assertIn("License present", markdown)

    def test_extra_ignore_dir_excludes_generated_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "README.md").write_text("# Example\n", encoding="utf-8")
            generated = root / "generated"
            generated.mkdir()
            (generated / "artifact.py").write_text("# TODO generated debt\n", encoding="utf-8")

            snapshot = analyze_repo(root, extra_ignore_dirs=["generated"])

            self.assertEqual(snapshot.todo_count, 0)
            self.assertEqual(snapshot.file_count, 1)

    def test_cli_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "README.md").write_text("# Example\n", encoding="utf-8")

            completed = subprocess.run(
                [sys.executable, "-m", "repo_health_snapshot", str(root), "--format", "json"],
                cwd=Path(__file__).resolve().parents[1],
                env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src")},
                text=True,
                capture_output=True,
                check=True,
            )

            payload = json.loads(completed.stdout)
            self.assertIn("score", payload)

    def test_fail_under_returns_two(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            self.assertEqual(main([temp_dir, "--fail-under", "100"]), 2)


if __name__ == "__main__":
    unittest.main()
