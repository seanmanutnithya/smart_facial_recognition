# Backend Setup Guide

## Architecture Layout

```text
backend/
├── components/
│   └── src/
│       ├── config/      # Settings & database connection
│       ├── constant/    # App constants & thresholds
│       ├── controller/  # Request/response handling
│       ├── global/      # Flowchart global placeholder (see global/README.md)
│       ├── helper/      # Security (JWT/Argon2) & FaceRecognizer adapter
│       ├── middleware/  # Auth dependencies & CORS setup
│       ├── model/       # SQLAlchemy ORM models
│       ├── router/      # FastAPI APIRouter endpoints
│       ├── service/     # Business logic & DB seed service
│       ├── utils/       # Shared serializers
│       └── validate/    # Pydantic schemas
├── migrations/          # Alembic database migrations
├── tests/               # Pytest API & rule tests
├── index.py             # FastAPI application entry point
├── .env                 # Local environment variables (gitignored)
├── .env.example         # Example environment variables
├── .gitignore
├── alembic.ini
└── requirements.txt
```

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

## 3. Run database migrations & seed initial data

```bash
alembic upgrade head
python -m components.src.service.seed_service
```

## 4. Run the FastAPI server

```bash
uvicorn index:app --reload
```

Then open in your browser:
- API Root: http://localhost:8000
- Health Check (tests DB): http://localhost:8000/health
- Interactive API Docs (Swagger UI): http://localhost:8000/docs

## 5. Run tests

```bash
pytest -v
```
