#!/bin/sh
set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Dance Studio API — starting up"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Ждём, пока PostgreSQL будет готов принимать соединения
echo "→ Waiting for PostgreSQL..."
until python -c "
import asyncio, asyncpg, os, sys
async def check():
    url = os.environ.get('DATABASE_URL','')
    # asyncpg не понимает +asyncpg в URL, убираем префикс
    url = url.replace('postgresql+asyncpg://', 'postgresql://')
    try:
        conn = await asyncpg.connect(url, timeout=3)
        await conn.close()
    except Exception as e:
        sys.exit(1)
asyncio.run(check())
" 2>/dev/null; do
    echo "  PostgreSQL not ready, retrying in 2s..."
    sleep 2
done
echo "  PostgreSQL is ready ✓"

# Применяем миграции Alembic
echo "→ Running Alembic migrations..."
alembic upgrade head
echo "  Migrations applied ✓"

# Заполняем тестовыми данными (только если SEED_DB=true)
if [ "${SEED_DB}" = "true" ]; then
    echo "→ Seeding database with test data..."
    python scripts/seed.py
    echo "  Seed complete ✓"
fi

echo "→ Starting uvicorn on 0.0.0.0:8000"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

exec uvicorn main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers 2 \
    --loop uvloop \
    --http httptools
