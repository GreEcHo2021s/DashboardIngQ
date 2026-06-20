#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""enriquecer_rrhh.py — completa rrhh.pagina_linkedin (+ personas_rrhh si AI lo infiere)."""
import argparse, re
import ddg_client as ddg
from base import con, ancla, upsert_fila, faltantes, DB_DEFAULT

def linkedin_de(resultados):
    for r in resultados:
        h = (r.get("href") or "")
        if "linkedin.com/company" in h:
            return h.split("?")[0]
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_DEFAULT); ap.add_argument("--limit", type=int)
    ap.add_argument("--ai", action="store_true"); a = ap.parse_args()
    c = con(a.db)
    ids = faltantes(c, "rrhh", "pagina_linkedin")[: a.limit or None]
    print(f"rrhh: {len(ids)} empresas sin linkedin")
    for i, eid in enumerate(ids, 1):
        nombre, web = ancla(c, eid)
        res = ddg.buscar(f"{nombre} Argentina linkedin company")
        li = linkedin_de(res)
        if li:
            upsert_fila(c, "rrhh", eid, {"pagina_linkedin": li}); c.commit()
        print(f"[{i}/{len(ids)}] {nombre[:40]:<40} -> {li or 'sin linkedin'}")
    print("rrhh: listo")

if __name__ == "__main__": main()
