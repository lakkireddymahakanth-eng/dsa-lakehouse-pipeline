.PHONY: install lint format test run up down dbt-test dashboard-build

install:
	python -m pip install -e ".[dev,dbt,dagster]"

lint:
	python -m ruff check .
	python -m ruff format --check .

format:
	python -m ruff format .

test:
	python -m pytest

run:
	dsa-ingest --start 2026-01-01 --end 2026-01-01

up:
	docker compose up --build

down:
	docker compose down

dbt-test:
	dbt build --project-dir dbt --profiles-dir dbt
