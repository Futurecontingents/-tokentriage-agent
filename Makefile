.PHONY: test lint format eval run docker-build docker-smoke check-docs

PYTHON ?= python

run:
	$(PYTHON) -m tokentriage.main --input examples/tasks.json --output /tmp/tokentriage-results.json --debug
	cat /tmp/tokentriage-results.json

test:
	pytest

lint:
	ruff check tokentriage tests scripts

format:
	ruff format tokentriage tests scripts

eval:
	$(PYTHON) -m tokentriage.eval.run_eval --input examples/tasks.json

check-docs:
	$(PYTHON) scripts/check_docs_sync.py

docker-build:
	docker build -t tokentriage-agent .

docker-smoke:
	mkdir -p output
	docker run --rm -v "$$(pwd)/examples:/input:ro" -v "$$(pwd)/output:/output" --env-file .env.example tokentriage-agent
	cat output/results.json
