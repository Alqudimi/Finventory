#!/bin/bash
# Finventory - Docker Entrypoint Script
# Developer: Abdulaziz Alqudimi
# Company: Alqudimi Technology

set -e

echo "Starting Finventory..."

# Parse DATABASE_URL using Python to handle URL encoding correctly
if [ -n "$DATABASE_URL" ]; then
    echo "Parsing DATABASE_URL..."
    DB_PARSED=$(python3 -c "
from urllib.parse import urlparse, unquote
import sys
try:
    url = urlparse('$DATABASE_URL')
    username = unquote(url.username) if url.username else 'finventory_user'
    password = unquote(url.password) if url.password else 'finventory_pass'
    hostname = unquote(url.hostname) if url.hostname else 'db'
    port = url.port or 5432
    database = unquote(url.path[1:]) if url.path and len(url.path) > 1 else 'finventory'
    print(f'{username}|{password}|{hostname}|{port}|{database}')
except Exception as e:
    print('ERROR|ERROR|db|5432|finventory', file=sys.stderr)
    sys.exit(1)
")
    IFS='|' read -r DB_USER DB_PASS DB_HOST DB_PORT DB_NAME <<< "$DB_PARSED"
    export PGPASSWORD="$DB_PASS"
else
    # Use individual environment variables
    DB_USER="${POSTGRES_USER:-finventory_user}"
    export PGPASSWORD="${POSTGRES_PASSWORD:-finventory_pass}"
    DB_HOST="${POSTGRES_HOST:-db}"
    DB_PORT="${POSTGRES_PORT:-5432}"
    DB_NAME="${POSTGRES_DB:-finventory}"
fi

# Wait for PostgreSQL to be ready
echo "Waiting for PostgreSQL at ${DB_HOST}:${DB_PORT}..."
max_attempts=30
attempt=0

while ! PGPASSWORD="$PGPASSWORD" pg_isready -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" > /dev/null 2>&1; do
    attempt=$((attempt + 1))
    if [ $attempt -ge $max_attempts ]; then
        echo "ERROR: PostgreSQL did not become ready in time"
        echo "Connection details: Host=$DB_HOST, Port=$DB_PORT, User=$DB_USER, Database=$DB_NAME"
        exit 1
    fi
    echo "Waiting for database... (attempt $attempt/$max_attempts)"
    sleep 2
done

echo "✓ PostgreSQL is ready!"

# Initialize database with seed data (script is idempotent)
echo "Initializing database tables and seed data..."
python -m backend.seed_data || {
    echo "Warning: Database seeding encountered an issue, but continuing..."
}

# Start the application
echo "✓ Starting application..."
exec "$@"
