.PHONY: install run test

install:
	pip install -e ".[dev]"

run:
	python scripts/run_experiment.py --data data/raw/weather_semarang.csv --output results

test:
	pytest -q
