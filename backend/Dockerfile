FROM python:3.12-slim

WORKDIR /app

ENV PYTHONPATH=/app \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml .

RUN pip install --no-cache-dir \
    fastapi==0.115.6 \
    "uvicorn[standard]==0.32.1" \
    "sqlalchemy[asyncio]==2.0.36" \
    asyncpg==0.30.0 \
    alembic==1.14.0 \
    "pydantic==2.10.3" \
    "pydantic-settings==2.7.0" \
    "httpx==0.28.1" \
    python-multipart==0.0.20 \
    pgvector==0.3.6 \
    gitpython==3.1.43 \
    "markdown-it-py==3.0.0" \
    "structlog==24.4.0"

# Source is volume-mounted in dev; copied here for production builds
COPY app/ ./app/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
