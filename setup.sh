#!/usr/bin/env bash
set -e

# Si composer.json ya existe, Laravel está en el repo — solo instalamos dependencias.
# Si no existe, scaffoldeamos desde cero (primer uso sin clonar).
if [ -f "composer.json" ]; then
  echo "==> Laravel detectado en el repo. Instalando dependencias..."
  docker compose run --rm --no-deps app composer install --no-interaction
else
  echo "==> Scaffolding Laravel desde cero..."
  TMPDIR=$(mktemp -d)
  docker run --rm \
    -v "$TMPDIR:/app" \
    -w /app \
    composer:2 \
    create-project laravel/laravel . --prefer-dist --no-interaction

  shopt -s dotglob
  for item in "$TMPDIR"/*; do
    name=$(basename "$item")
    [[ "$name" == ".gitignore" ]]  && continue
    [[ "$name" == ".env.example" ]] && continue
    mv "$item" "$(pwd)/"
  done
  rm -rf "$TMPDIR"

  echo "==> Instalando Inertia + paquetes JS..."
  docker compose run --rm --no-deps app composer require inertiajs/inertia-laravel --no-interaction
fi

echo "==> Instalando dependencias JS..."
docker compose run --rm --no-deps \
  -v "$(pwd):/var/www/html" \
  -w /var/www/html \
  node:22-alpine \
  sh -c "npm install"

echo "==> Copiando .env y generando clave..."
[ -f .env ] || cp .env.example .env
docker compose build app
docker compose run --rm --no-deps app php artisan key:generate

echo "==> Levantando servicios..."
docker compose up -d

echo "==> Esperando base de datos..."
docker compose exec app php artisan migrate:fresh --seed

echo ""
echo "Listo! App en http://localhost:8000"
echo "Para Vite: docker compose --profile dev up vite -d"
