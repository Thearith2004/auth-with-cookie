#!/bin/sh
set -e

echo "⏳ Waiting for PostgreSQL to be ready..."

until python3 -c "
import psycopg2, os
conn = psycopg2.connect(os.environ['DATABASE_URL'])
conn.close()
" 2>/dev/null; do
  echo "   postgres not ready, retrying in 2s..."
  sleep 2
done

echo "✓ PostgreSQL is ready"

echo "🌱 Running seed..."
python3 seed.py

echo "🚀 Starting server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
