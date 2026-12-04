# Local development. Run inside your virtual environment.
# CI enforces the same checks on every PR (see .github/workflows, M1).

.PHONY: install check lint fmt type test

install: ## Install the project with its dev tools (in your venv)
	python3 -m pip install -e ".[dev]"

check: lint type test ## Everything CI enforces on a PR

lint:
	ruff check src tests

fmt: ## Auto-format and auto-fix
	ruff format src tests
	ruff check --fix src tests

type:
	mypy

test:
	pytest --cov=agent