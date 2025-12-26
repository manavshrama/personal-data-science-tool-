# Contributing

Thanks for considering contributing! A few quick notes to help you get started:

- Run tests locally: `make install-dev` then `make test`
- Use `pre-commit` to run linters and formatters before committing: `pre-commit install` and `pre-commit run --all-files`.
- Follow the existing code style (PEP8). We use `flake8` and `isort` in pre-commit hooks.
- If your PR introduces new runtime dependencies, update `requirements.txt` and note them in the PR description.
- Use the PR template (`.github/PULL_REQUEST_TEMPLATE.md`) when opening a PR — it includes deployment/QA checklist.
