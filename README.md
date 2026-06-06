# repo-health-snapshot

[![CI](https://github.com/liuxiao7710-code/repo-health-snapshot/actions/workflows/ci.yml/badge.svg)](https://github.com/liuxiao7710-code/repo-health-snapshot/actions/workflows/ci.yml)

`repo-health-snapshot` is a small, zero-dependency CLI for maintainers who want a quick read on repository hygiene before a release, grant application, security review, or handoff.

It scans a local repository and reports the basics that often decide whether a project feels maintained:

- README, license, package metadata, changelog, and gitignore
- CI workflow and test presence
- contributing and security policy files
- TODO/FIXME debt count
- Markdown or JSON output for humans and automation

## Install

```bash
python -m pip install .
```

## Usage

```bash
repo-health-snapshot /path/to/repo
repo-health-snapshot /path/to/repo --format json
repo-health-snapshot /path/to/repo --fail-under 80
repo-health-snapshot /path/to/repo --ignore-dir generated --ignore-dir fixtures
```

Example Markdown output:

```markdown
# Repository Health Snapshot

Score: 85/100

## Passing Checks
- README present
- License present

## Attention Needed
- Security policy missing
```

Example JSON output from this repository:

```json
{
  "score": 100,
  "max_score": 100,
  "file_count": 12,
  "todo_count": 11
}
```

## Why this exists

Maintainers often know what is wrong in their projects, but the checklist lives in their head. This tool makes that checklist repeatable and easy to run in CI.

## Maintenance roadmap

- Add ecosystem-specific checks for Python, Node.js, Go, and Rust repositories.
- Add compact CI annotations for failed checks.
- Add a fixture suite with common repository layouts.
- Document recommended score thresholds for early-stage and mature projects.

## Development

```bash
python -m unittest discover -s tests
```

## License

MIT
