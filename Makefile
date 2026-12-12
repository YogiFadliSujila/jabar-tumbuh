.PHONY: setup setup-dev api web test lint fmt sync lock migrate openapi

ifeq ($(OS),Windows_NT)
VENV_PY := .venv\Scripts\python.exe
else
VENV_PY := .venv/bin/python
endif

PYTHON ?= python

setup:        ## install production backend dependencies into backend/.venv
	cd backend && $(PYTHON) -m venv .venv
	cd backend && $(VENV_PY) -m pip install -r requirements.txt

setup-dev: setup  ## add local-only ingestion/lock tooling (curl_cffi) to the venv
	cd backend && $(VENV_PY) -m pip install -r requirements-dev.txt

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

lock:         ## rebuild both lock files (requires pip-tools in the venv)
	cd backend && $(VENV_PY) -m piptools compile --strip-extras --output-file=requirements.txt requirements.in
	cd backend && $(VENV_PY) -m piptools compile --strip-extras --constraint=requirements.txt --output-file=requirements-dev.txt requirements-dev.in

sync:         ## local/CI only: pull Galura into Supabase (requires make setup-dev)
	cd backend && $(VENV_PY) -m app.ingestion.run --all

migrate:      ## apply supabase/migrations using DATABASE_URL from .env
	cd backend && $(VENV_PY) ../scripts/apply_migrations.py

openapi:      ## export OpenAPI schema to backend/openapi.json
	cd backend && $(VENV_PY) ../scripts/export_openapi.py
