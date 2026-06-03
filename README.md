# repo-health-snapshot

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

## Why this exists

Maintainers often know what is wrong in their projects, but the checklist lives in their head. This tool makes that checklist repeatable and easy to run in CI.

## Development

```bash
python -m unittest discover -s tests
```

## License

MIT
