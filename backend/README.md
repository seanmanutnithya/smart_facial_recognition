# Backend Setup Guide

## 1. Start PostgreSQL (with pgvector)

From the project root (`/home/daddyyav/Documents/Smart-Facial-Recognition`):

```bash
docker compose up -d
```

## 2. Create Python virtual environment & install packages

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Run the FastAPI server

```bash
uvicorn app.main:app --reload
```

Then open in your browser:
- API Root: http://localhost:8000
- Health Check (tests DB): http://localhost:8000/health
- Interactive API Docs (Swagger UI): http://localhost:8000/docs
