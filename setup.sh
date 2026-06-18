#!/usr/bin/env bash
set -e

echo "==> Scaffolding Laravel project into temp dir..."
TMPDIR=$(mktemp -d)
docker run --rm \
  -v "$TMPDIR:/app" \
  -w /app \
  composer:2 \
  create-project laravel/laravel . --prefer-dist --no-interaction

echo "==> Merging Laravel files (keeping existing docker/CLAUDE.md/.gitignore)..."
# Move everything except files we already have
shopt -s dotglob
for item in "$TMPDIR"/*; do
  name=$(basename "$item")
  # Skip files we want to keep from the repo
  [[ "$name" == ".gitignore" ]] && continue
  [[ "$name" == ".env.example" ]] && continue
  mv "$item" "$(pwd)/"
done
rm -rf "$TMPDIR"

echo "==> Copying .env..."
cp .env.example .env

echo "==> Building PHP image..."
docker compose build app

echo "==> Generating APP_KEY..."
docker compose run --rm app php artisan key:generate

echo "==> Installing Inertia + React..."
docker compose run --rm app composer require inertiajs/inertia-laravel

docker compose run --rm --no-deps \
  -e HOME=/tmp \
  node:22-alpine \
  sh -c "cd /var/www/html && npm install @inertiajs/react react react-dom"

echo "==> Starting services..."
docker compose up -d

echo "==> Running migrations..."
docker compose exec app php artisan migrate

echo ""
echo "Done! App running at http://localhost:8000"
echo "Vite dev server: docker compose --profile dev up vite"
