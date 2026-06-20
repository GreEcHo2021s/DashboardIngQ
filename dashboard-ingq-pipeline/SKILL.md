---
name: completar-base-ingq
description: >
  Skill COMPLEMENTARIA del proyecto DashboardIngQ para COMPLETAR/ENRIQUECER la
  base de datos de empresas: dado un nombre o una web, busca en DuckDuckGo y
  rellena los huecos (web, logo, rubros, ubicación + lat/long, LinkedIn,
  financiero, pertenencia), deduplica e incorpora fuentes nuevas (GAPP, CAEM,
  AOG, CAME, parques) y exporta los 10 CSV de Laravel. Activarla cuando el
  usuario pida "completá/enriquecé la base", "faltan datos de estas empresas",
  "agregá la fuente X" o "exportá los CSV para Laravel". NO es el front-end ni
  las migrations: es el paso de relleno y normalización de datos.
---

# Completar base de empresas — DashboardIngQ (skill complementaria)

Se activa puntualmente para **completar datos**: parte de la base existente
(o de una fuente nueva), busca lo que falta y lo deja en el formato CSV de
Laravel. Convive en el mismo proyecto; no reemplaza al pipeline de producción.

## Estructura de la carpeta (TODO vive acá)
```
dashboard-ingq-pipeline/
├── run_all.py              # orquestador (corre todo o etapas sueltas)
├── schema/target_schema.sql# las 10 tablas, espejo de los CSV
├── fuentes/                # inputs crudos + JSON scrapeados + los 10 CSV de ejemplo
├── extractores/            # 1 script por fuente (corren solos, escriben en fuentes/)
│   ├── scraper_gapp.py     #   GAPP: REST API paginada (?page=N) + fallback HTML
│   └── scraper_caem.py     #   CAEM: listado paginado + ficha por empresa
├── enriquecimiento/        # 1 script por TIPO de dato (corren solos, resumibles)
│   ├── ddg_client.py       #   búsqueda DDG + LLM gratis duck.ai + cache en disco
│   ├── base.py             #   helpers: ancla (web/nombre), upsert, faltantes()
│   ├── enriquecer_web.py        # pagina_web + imagen_logo  (tabla 09)
│   ├── enriquecer_rubros.py     # rubro principal + adicionales (tabla 06)
│   ├── enriquecer_ubicacion.py  # dirección + lat/long (Nominatim) (tabla 08)
│   ├── enriquecer_rrhh.py       # linkedin + headcount (tabla 10)
│   ├── enriquecer_financiero.py # cotiza bolsa + url + neto (tabla 07)
│   └── enriquecer_pertenencia.py# origen/propiedad: LLM elige del catálogo fijo
│                                #   + salida/revision_pertenencia.csv (confianza)
├── transformar/
│   ├── ingesta.py          # fuente → staging.db (empresas, dedupe, siembra web)
│   └── staging_io.py       # CSV ⇄ SQLite (round-trip exacto)
├── staging.db              # SQLite de procesamiento (NO es la DB de producción)
└── salida/                 # los 10 CSV listos para importar a Laravel
```

## Las 10 tablas destino (orden de carga = FKs)
1 `pertenencia_principales` · 2 `pertenencia_especificas` · 3 `empresas` ·
4 `empresa_pertenencia_especifica` (N:M) · 5 `rubros` ·
6 `rubros_empresas` (1 principal + JSON adicionales) · 7 `datos_financieros_empresas` ·
8 `ubicaciones` (1:N, con lat/long) · 9 `descripciones` (incluye `pagina_web`,
`imagen_logo`, `historia`) · 10 `rrhh`.
> `10_rrhh.csv` viene en **latin-1**; `id_rubros_adicionales` es **JSON** (`"[3]"`).

## Flujo y dependencia clave
`pagina_web` (tabla 9) + identidad (tabla 3) son el **ancla**: con la web/nombre,
cada enriquecedor busca en DuckDuckGo y completa SU tabla. Por eso `enriquecer_web`
corre **primero**.

```
fuente ─(extractor)→ fuentes/*.json ─(ingesta)→ staging.db.empresas
      ─(enriquecer_web)→ pagina_web ─(resto de enriquecedores)→ tablas 6-10
      ─(staging_io exportar)→ salida/01..10.csv
```

## Cómo correr (TODO está dividido para debuggear)
```bash
pip install pdfplumber openpyxl ddgs requests beautifulsoup4

# 1) base de ejemplo (química) como semilla
python run_all.py seed

# 2) bajar fuentes nuevas (cada scraper corre solo; --page N para debug de 1 página)
python extractores/scraper_gapp.py --detalle --check      # GAPP, todas las páginas
python extractores/scraper_caem.py --check                # CAEM
python run_all.py ingestar gapp caem                      # meterlas al staging

# 3) enriquecer — UNA etapa a la vez si algo falla
python run_all.py enriquecer web                          # sólo web+logo
python run_all.py enriquecer pertenencia --ai             # clasifica origen/propiedad
python run_all.py enriquecer all --ai                     # todo, con LLM gratis

# 4) exportar a los CSV de Laravel
python run_all.py exportar          # -> salida/01..10.csv
```

## Decisiones cerradas con el usuario
- **Geocoding = Nominatim** (OSM, gratis, 1 req/seg). Confirmado.
- **Pertenencia = la elige el LLM** (`enriquecer_pertenencia --ai`), best-effort,
  con `salida/revision_pertenencia.csv` (confianza + motivo). Se refina luego con
  un script aparte de normalización/criterios — NO tratar la clasificación como
  definitiva.

## Dónde vive / cómo se activa (Claude CLI)
- Carpeta autocontenida dentro del repo `DashboardIngQ`. Todos los scripts toman
  `--db` y `--out`, así que la base (`staging.db`) y la `salida/` pueden vivir
  donde el proyecto quiera; por defecto cuelgan de esta carpeta.
- Es complementaria: activarla SÓLO para tareas de completar/enriquecer datos,
  no para el día a día del front-end o las migrations.

## Reglas para Claude al operar esta skill
1. **Pedir/confirmar el schema** antes de exportar si el usuario tocó las migrations.
2. **Dedupe por `clave`** (nombre normalizado: sin acentos, sin S.A./S.R.L.) y,
   una vez enriquecido, por **dominio** (más confiable que el nombre).
3. **Nunca pisar datos cargados a mano**: los enriquecedores usan `COALESCE`
   (sólo completan vacíos). Re-correr es seguro e idempotente.
4. **DuckDuckGo AI (duck.ai) es no oficial**: si se cae, las etapas siguen con la
   capa heurística. Nunca bloquear el pipeline por el LLM.
5. **Geocoding** (lat/long) NO sale de DuckDuckGo → `enriquecer_ubicacion` usa
   Nominatim (OSM, 1 req/seg). Decidido; si en el futuro hay key de Google Maps,
   cambiar sólo `geocode_nominatim()`.
6. **Validar con round-trip** (`staging_io.py roundtrip`) si se cambió el schema.

## Agregar una fuente nueva
1. Nuevo `extractores/scraper_<fuente>.py` que escriba `fuentes/<fuente>.json`
   con `{"asociados":[{"nombre":..., "url":..., "web":...}]}`.
2. Sumar el caso en `transformar/ingesta.py` (o reusar `ingest_json`).
3. `ingestar` → `enriquecer` → `exportar`. No tocar el resto.
