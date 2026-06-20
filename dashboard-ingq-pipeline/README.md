# DashboardIngQ — Pipeline de relevamiento

Lleva fuentes de empresas (Oil&Gas, Minería, Química, Parques) al formato CSV
de Laravel (10 tablas). Ver `SKILL.md` para el detalle operativo.

TL;DR:
    pip install pdfplumber openpyxl ddgs requests beautifulsoup4
    python run_all.py seed
    python extractores/scraper_gapp.py --detalle --check
    python run_all.py ingestar gapp
    python run_all.py enriquecer all --ai
    python run_all.py exportar          # -> salida/01..10.csv

Validado: round-trip exacto de los 10 CSV (staging_io.py roundtrip).
