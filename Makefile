.PHONY: check fix fmt fmt-check lint setup

## point git at the committed hook scripts — run once after cloning
setup:
	git config core.hooksPath .githooks

## run all checks without modifying anything — use this in CI and before committing
check: fmt-check lint

## auto-format + auto-fix lint issues — use during dev
fix: fmt
	uv run ruff check --fix src/

fmt:
	uv run ruff format src/

fmt-check:
	uv run ruff format --check src/

lint:
	uv run ruff check src/
