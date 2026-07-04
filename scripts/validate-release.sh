#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export JWT_SECRET_KEY="${JWT_SECRET_KEY:-test-release-validation-secret-key-000000000000}"

echo "==> Backend route/import and migration smoke tests"
python -m unittest discover -s backend/tests

if [[ "${RUN_DATABASE_MIGRATIONS:-0}" == "1" ]]; then
  echo "==> Alembic upgrade against configured database"
  alembic upgrade head
fi

echo "==> Frontend production build"
npm run frontend:build
