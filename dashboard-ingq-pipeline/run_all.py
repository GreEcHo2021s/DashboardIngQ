#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
run_all.py — orquestador. Corre el pipeline completo o etapas sueltas (debug).

Cada etapa es un subcomando independiente y resumible. Si una falla, corrés
sólo esa de nuevo sin re-hacer el resto. Ese es el diseño "bien dividido".

  python run_all.py todo                  # seed -> (scrapers ya bajados) -> enriquecer -> exportar
  python run_all.py seed                  # carga el ejemplo químico como base
  python run_all.py ingestar gapp caem    # mete fuentes scrapeadas al staging
  python run_all.py enriquecer web        # SOLO una etapa de enriquecimiento
  python run_all.py enriquecer all --ai   # todas las etapas, con LLM gratis
  python run_all.py exportar              # staging.db -> salida/*.csv (formato Laravel)

Scrapers (corren aparte, escriben en fuentes/):
  python extractores/scraper_gapp.py --detalle --check
  python extractores/scraper_caem.py --check
  python extractores/scraper_iapg.py --check
"""
import argparse, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "staging.db")
ENR = os.path.join(HERE, "enriquecimiento")
TR = os.path.join(HERE, "transformar")
ETAPAS = ["web", "rubros", "ubicacion", "rrhh", "financiero", "pertenencia"]

def run(script, *args, cwd=None):
    cmd = [sys.executable, script, *args]
    print("›", " ".join(os.path.basename(x) if i == 1 else x for i, x in enumerate(cmd)))
    subprocess.run(cmd, cwd=cwd, check=False)

def enriquecer(cuales, ai):
    extra = ["--ai"] if ai else []
    for et in (ETAPAS if cuales in (["all"], []) else cuales):
        run(os.path.join(ENR, f"enriquecer_{et}.py"), "--db", DB, *extra, cwd=ENR)

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("seed")
    p_i = sub.add_parser("ingestar"); p_i.add_argument("fuentes", nargs="+")
    p_e = sub.add_parser("enriquecer"); p_e.add_argument("etapas", nargs="*", default=["all"])
    p_e.add_argument("--ai", action="store_true")
    sub.add_parser("exportar")
    p_t = sub.add_parser("todo"); p_t.add_argument("--ai", action="store_true")
    a = ap.parse_args()

    if a.cmd == "seed":
        run(os.path.join(TR, "ingesta.py"), "seed-quimica", "--db", DB, cwd=TR)
    elif a.cmd == "ingestar":
        for f in a.fuentes: run(os.path.join(TR, "ingesta.py"), f, "--db", DB, cwd=TR)
    elif a.cmd == "enriquecer":
        enriquecer(a.etapas, a.ai)
    elif a.cmd == "exportar":
        run(os.path.join(TR, "staging_io.py"), "exportar", "--db", DB,
            "--out", os.path.join(HERE, "salida"), cwd=TR)
    elif a.cmd == "todo":
        run(os.path.join(TR, "ingesta.py"), "seed-quimica", "--db", DB, cwd=TR)
        enriquecer(["all"], a.ai)
        run(os.path.join(TR, "staging_io.py"), "exportar", "--db", DB,
            "--out", os.path.join(HERE, "salida"), cwd=TR)

if __name__ == "__main__": main()
