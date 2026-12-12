.PHONY: sync demo check api scenarios wheels
sync:
	uv sync --locked --all-packages

demo:
	uv run --locked --package whisky-tasting whisky-tasting

check:
	uv run --locked ruff check .
	uv run --locked ruff format --check .
	uv run --locked mypy
	uv run --locked mypy --strict examples/typed_consumer.py
	uv run --locked pytest -q
	uv run --locked python scripts/check_dependencies.py
	uv run --locked python scripts/check_api.py
	uv run --locked python scripts/scenarios.py

api:
	uv run --locked python scripts/check_api.py

scenarios:
	uv run --locked python scripts/scenarios.py

wheels:
	uv run --locked python scripts/check_wheels.py
