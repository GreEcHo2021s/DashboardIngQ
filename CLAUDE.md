# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Stack

Laravel 11 · Inertia.js v3 · React 19 · **JSX** (no TypeScript) · Vite · Tailwind CSS v4 · PHP 8.4

## Domain

Dashboard de empresas del **sector químico argentino**. Entidad central: `Empresa`, con 10 tablas relacionadas: pertenencia principal/específica, rubros, datos financieros, ubicaciones, descripciones, RRHH.

## Commands

### Setup
```bash
composer install
npm install
cp .env.example .env
php artisan key:generate
php artisan migrate --seed
```

### Development (run in parallel terminals)
```bash
php artisan serve     # Laravel on http://localhost:8000
npm run dev           # Vite HMR on http://localhost:5173
```

### Testing
```bash
php artisan test                     # All PHP tests
php artisan test --filter=UserTest   # Single test class
```

### Linting & formatting
```bash
./vendor/bin/pint         # PHP formatting
./vendor/bin/phpstan analyse
npx eslint resources/js
```

### Build
```bash
npm run build
php artisan optimize
```

### Common Artisan
```bash
php artisan make:model Post -mfc
php artisan make:request StorePostRequest
php artisan route:list
php artisan tinker
```

## Architecture

### Request lifecycle
```
Browser → routes/web.php → Middleware (HandleInertiaRequests) → Controller
        → Inertia::render('Empresas/Index', $props)
        → resources/js/Pages/Empresas/Index.jsx
        → Full HTML on first load; JSON on subsequent Inertia navigations
```

### Key files

- **`app/Http/Middleware/HandleInertiaRequests.php`** — `share()` defines global props (auth, flash, CSRF). Add shared data here, not in controllers.
- **`resources/js/app.jsx`** — bootstraps Inertia. Pages resolved as `./Pages/${name}.jsx` (eager glob).
- **`resources/js/Layouts/AppLayout.jsx`** — persistent shell layout; wrap pages via `Page.layout = page => <AppLayout>{page}</AppLayout>`.
- **`vite.config.js`** — entry: `resources/js/app.jsx`. Alias `@` → `resources/js/`.
- **`routes/web.php`** — all routes here. Root `/` redirects to `/empresas`. Sub-resources are nested under `empresas/{empresa}` (ubicaciones, financiero, descripcion, rrhh).

### Data model

`Empresa` is the hub. Use `Empresa::scopeConTodo()` to eager-load all relations in one query. Seeder order matters (FK constraints): `PertenenciaPrincipal → PertenenciaEspecifica → Rubro → Empresa`.

### Forms

Use `useForm` from `@inertiajs/react` — handles CSRF, progress, and server validation errors. Don't use `fetch`/`axios` for Inertia routes.

### Pages convention

Files under `resources/js/Pages/` use `.jsx`. Props are passed directly from `Inertia::render()`; no TypeScript interfaces — validate shape at the PHP layer (FormRequests).

## Data pipeline (`dashboard-ingq-pipeline/`)

Python ETL that scrapes sources (GAPP, CAEM, etc.), enriches company data via DuckDuckGo/Nominatim, and exports 10 CSVs ready for `php artisan migrate --seed`. Operates on `staging.db` (SQLite), **not** the Laravel DB.

```bash
cd dashboard-ingq-pipeline
pip install pdfplumber openpyxl ddgs requests beautifulsoup4
python run_all.py seed
python run_all.py enriquecer all --ai
python run_all.py exportar          # → salida/01..10.csv
```

See `dashboard-ingq-pipeline/SKILL.md` for the full pipeline reference. Activate only for data enrichment tasks, not front-end or migration work.

## Environment notes

- `APP_URL` must match the browser origin (affects CSRF and Inertia redirects).
- `VITE_*` vars are the only ones exposed to the frontend via `import.meta.env`.
