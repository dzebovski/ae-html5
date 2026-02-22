# API Server (Galika HTML5 Convertor)

FastAPI backend for the convert pipeline (AE → ZIP → HTML5/GSAP).

## Python version

**Use Python 3.11 or 3.12.** Python 3.14 is not yet supported by Pydantic’s native extensions (pydantic-core/PyO3).

- **pyenv:** `pyenv install 3.12.0` then `pyenv local 3.12.0` (or use `.python-version`).
- **Homebrew:** `brew install python@3.12`, then create venv with `/opt/homebrew/opt/python@3.12/bin/python3.12 -m venv .venv`.

## Setup and run

```bash
cd apps/api-server
source .venv/bin/activate   # if .venv already exists with Python 3.12
# or: /opt/homebrew/opt/python@3.12/bin/python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API: http://localhost:8000  
Docs: http://localhost:8000/docs

## Environment

Optional `.env`:

- `SECRET_KEY` — for JWT signing (default: dev key)
- `STORAGE_PATH` — project storage root (default: `storage`)
- `PREVIEW_BASE_URL` — base URL for preview links (default: `http://localhost:3000`)
