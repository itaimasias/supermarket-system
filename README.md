# Supermarket System (V1.0)

Two FastAPI services + PostgreSQL + Alembic + Nginx static frontend.

## Quick start
```bash
docker compose up --build
# Open http://localhost:8080
```

## Services
- checkout-api (8001) – POST /purchase, GET /products
- analytics-api (8002) – /metrics/*
- migrations – Alembic upgrade head
- seed – loads CSVs from seed/data
- frontend (nginx :8080) – serves static and proxies /api/*
