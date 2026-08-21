.PHONY: setup format check test run

setup:
	bash scripts/setup_dev.sh

format:
	.venv/bin/black --line-length 100 src tests
	.venv/bin/ruff check --fix src tests

check:
	.venv/bin/black --check --line-length 100 src tests
	.venv/bin/ruff check src tests
	.venv/bin/pyright
	.venv/bin/lint-imports

test:
	.venv/bin/pytest -q

run:
	.venv/bin/python -m src.main
