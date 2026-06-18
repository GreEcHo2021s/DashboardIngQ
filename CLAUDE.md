# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Stack

Laravel 11 · Inertia.js v2 · React 18 · TypeScript · Vite · Tailwind CSS · PHP 8.4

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
php artisan serve          # Laravel on http://localhost:8000
npm run dev                # Vite HMR on http://localhost:5173
php artisan queue:work     # Queue worker (if using jobs)
```

### Testing
```bash
php artisan test                          # All PHP tests
php artisan test --filter=UserTest        # Single test class
php artisan test tests/Feature/Auth/      # Single directory
npx vitest                                # JS unit tests
npx vitest run resources/js/Components/  # Single component
```

### Linting & formatting
```bash
./vendor/bin/pint                         # PHP formatting (Laravel Pint)
./vendor/bin/phpstan analyse              # Static analysis
npx eslint resources/js                   # JS/TS lint
npx tsc --noEmit                          # TypeScript check
```

### Build
```bash
npm run build          # Production assets
php artisan optimize   # Cache config/routes/views
```

### Common Artisan
```bash
php artisan make:model Post -mfc         # Model + migration + factory + controller
php artisan make:request StorePostRequest
php artisan make:inertia Posts/Index     # Inertia page component stub (if installed)
php artisan route:list --path=api
php artisan tinker
```

## Architecture

### Request lifecycle
```
Browser → Laravel Router (routes/web.php)
        → Middleware (HandleInertiaRequests)
        → Controller
        → Inertia::render('PageName', $props)
        → Vite serves React component (resources/js/Pages/PageName.tsx)
        → Response (full HTML on first load, JSON on subsequent Inertia navigations)
```

### Key integration points

**`app/Http/Middleware/HandleInertiaRequests.php`** — the Inertia middleware. Its `share()` method defines global props available to every page (auth user, flash messages, CSRF). Add shared data here, not in individual controllers.

**`resources/js/app.tsx`** — bootstraps Inertia on the client. Configures the `createInertiaApp` call, sets the progress bar, and wraps the app in global providers (e.g., a theme provider).

**`resources/js/Pages/`** — one file per route. Each file must default-export a React component. Props are typed via the `PageProps` interface in `resources/js/types/index.d.ts`.

**`vite.config.ts`** — uses `laravel-vite-plugin` to inject Vite manifests into Blade and `@vitejs/plugin-react` for JSX/TSX. Input entry points must be listed here.

**`routes/web.php`** — all Inertia routes live here (not `api.php`). Route model binding works normally; bound models are passed to the controller and forwarded as Inertia props.

### Directory conventions
```
app/
  Http/
    Controllers/     # Thin; delegate to Actions or Services
    Middleware/
    Requests/        # Form Request validation lives here
  Models/
  Actions/           # Single-responsibility action classes (optional but recommended)

resources/js/
  Pages/             # Inertia page components (mirrors route structure)
  Components/        # Shared/reusable React components
  Layouts/           # Persistent layout wrappers
  hooks/             # Custom React hooks
  types/             # TypeScript interfaces; PageProps lives here
  lib/               # Utility functions

database/
  migrations/
  factories/
  seeders/
```

### TypeScript & props

Controller props must match the TypeScript interface. The pattern:

```php
// Controller
return Inertia::render('Posts/Index', [
    'posts' => PostResource::collection($posts),
    'filters' => $request->only(['search', 'status']),
]);
```

```ts
// resources/js/Pages/Posts/Index.tsx
interface Props {
  posts: PaginatedResource<Post>;
  filters: { search?: string; status?: string };
}

export default function Index({ posts, filters }: Props) { … }
```

### Forms

Use `useForm` from `@inertiajs/react` for form state and submission — it handles CSRF, progress, and server-side validation errors automatically. Do not use `fetch`/`axios` for form submissions to Inertia routes.

### Layouts

Wrap pages in a persistent layout via the `layout` export to avoid full remounts on navigation:

```ts
Index.layout = (page: ReactNode) => <AppLayout>{page}</AppLayout>;
```

### API routes

Reserve `routes/api.php` for true JSON APIs consumed by third parties or mobile clients. Inertia pages should use `routes/web.php` and rely on Inertia's JSON protocol for partial reloads.

## Environment notes

- `APP_URL` must match the origin used in the browser (affects CSRF and Inertia redirects).
- `VITE_*` prefixed vars are the only ones exposed to the frontend via `import.meta.env`.
- Queue driver defaults to `sync` in `.env.example`; change to `redis` or `database` for async jobs.
