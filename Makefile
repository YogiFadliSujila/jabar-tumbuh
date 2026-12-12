.PHONY: setup api web test lint fmt sync lock

ifeq ($(OS),Windows_NT)
VENV_PY := .venv\Scripts\python.exe
else
VENV_PY := .venv/bin/python
endif

PYTHON ?= python

setup:        ## install backend dependencies into backend/.venv
	cd backend && $(PYTHON) -m venv .venv
	cd backend && $(VENV_PY) -m pip install -r requirements.txt

api:          ## run the API locally on port 8000
	cd backend && $(VENV_PY) -m uvicorn app.main:app --reload --port 8000

web:          ## run the frontend locally (Fase 5)
	cd frontend && npm run dev

test:         ## run backend tests (and frontend tests once scaffolded)
	cd backend && $(VENV_PY) -m pytest -q
ifeq ($(wildcard frontend/package.json),)
	@echo frontend/package.json not found - skipping frontend tests (Fase 5)
else
	cd frontend && npm run test --if-present
endif

lint:         ## lint backend and scripts (and frontend once scaffolded)
	cd backend && $(VENV_PY) -m ruff check . ../scripts
	cd backend && $(VENV_PY) -m ruff format --check . ../scripts
ifeq ($(wildcard frontend/package.json),)
	@echo frontend/package.json not found - skipping frontend lint (Fase 5)
else
	cd frontend && npm run lint --if-present
endif

fmt:          ## format backend code
	cd backend && $(VENV_PY) -m ruff format .

lock:         ## rebuild backend/requirements.txt (requires pip-tools)
	cd backend && $(VENV_PY) -m piptools compile --strip-extras --output-file=requirements.txt requirements.in

sync:         ## pull all Galura datasets into Supabase (Fase 2)
	cd backend && $(VENV_PY) -m app.ingestion.run --all
