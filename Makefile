.PHONY: help install serve test smoke api ui diagram loadtest clean

help:
	@echo "Targets:"
	@echo "  make install    Install deps + the Playwright Chromium browser"
	@echo "  make serve      Run the demo bank at http://localhost:8000"
	@echo "  make test       Run the full suite (UI + API)"
	@echo "  make smoke      Run only the smoke subset"
	@echo "  make api        Run only API tests"
	@echo "  make ui         Run only UI tests"
	@echo "  make loadtest   Run the Locust load test + rebuild its charts"

install:
	pip install -r requirements.txt
	python -m playwright install chromium

serve:
	python -m uvicorn app.main:app --reload --port 8000

test:
	pytest

smoke:
	pytest -m smoke

api:
	pytest -m api

ui:
	pytest -m ui

diagram:
	python docs/make_diagram.py
	python loadtest/make_diagram.py

loadtest:
	python loadtest/run_loadtest.py --users 30 --spawn-rate 5 --run-time 60s
	python loadtest/build_charts.py

clean:
	rm -rf .pytest_cache test-results **/__pycache__ docs/images/*.png docs/loadtest
