.PHONY: setup api web test lint sync fmt
setup:        ## install dependensi backend (frontend: npm ci di folder frontend)
	cd backend && python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
api:          ## jalankan API lokal
	cd backend && . .venv/bin/activate && uvicorn app.main:app --reload --port 8000
web:          ## jalankan frontend lokal
	cd frontend && npm run dev
test:         ## jalankan semua tes
	cd backend && . .venv/bin/activate && pytest -q
	cd frontend && npm run test --if-present
lint:
	cd backend && . .venv/bin/activate && ruff check . && ruff format --check .
	cd frontend && npm run lint --if-present
fmt:
	cd backend && . .venv/bin/activate && ruff format .
sync:         ## tarik semua dataset Galura -> Supabase (skrip dibuat di Fase 2)
	cd backend && . .venv/bin/activate && python -m app.ingestion.run --all
