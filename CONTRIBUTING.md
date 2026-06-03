# Contributing

Thanks for helping improve `repo-health-snapshot`.

## Local setup

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

## Good first contributions

- Add checks for more ecosystems.
- Improve Markdown or JSON output.
- Add fixtures for real repository layouts.
- Tune scoring weights with maintainer feedback.

## Pull request checklist

- Keep the CLI zero-dependency unless a dependency removes meaningful complexity.
- Add or update tests for behavior changes.
- Update README examples when user-facing output changes.
- Keep checks explainable; users should understand why a repository passed or failed.
