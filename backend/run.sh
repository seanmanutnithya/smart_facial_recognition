#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

echo "1. Starting PostgreSQL (Docker)..."
if [ -n "$(docker ps -aq -f name=^attendance_postgres$)" ]; then
    docker start attendance_postgres >/dev/null
    until docker exec attendance_postgres pg_isready -U attendance_user -d attendance_db >/dev/null 2>&1; do
        sleep 1
    done
else
    (cd .. && docker compose up -d --wait)
fi

if [ ! -d ".venv" ]; then
    echo "2. Creating Python virtual environment..."
    python3 -m venv .venv
fi

source .venv/bin/activate

echo "3. Installing dependencies..."
pip install -q -r requirements.txt

if [ ! -f ".env" ] && [ -f ".env.example" ]; then
    echo "4. Creating .env from .env.example..."
    cp .env.example .env
fi

echo "5. Running database migrations..."
alembic upgrade head

echo "6. Seeding sample data (safe if already seeded)..."
python -m components.src.service.seed_service

echo "7. Starting FastAPI server at http://127.0.0.1:8000/docs ..."
uvicorn index:app --reload
