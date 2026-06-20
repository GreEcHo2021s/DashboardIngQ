#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""enriquecer_web.py — completa descripciones.pagina_web + imagen_logo.
   Anclaje: nombre. python enriquecer_web.py --db staging.db [--ai] [--limit N]"""
import argparse, re
import ddg_client as ddg
from base import con, ancla, upsert_fila, faltantes, DB_DEFAULT

def web_de(nombre, resultados):
    toks = [t for t in re.split(r"\W+", nombre.lower()) if len(t) > 2][:2]
    for r in resultados:
        h = ddg.host_de(r.get("href"))
        if h and not ddg.es_agregador(r.get("href")) and any(t in h for t in toks):
            return f"https://{h}", h
    return None, None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_DEFAULT); ap.add_argument("--limit", type=int)
    ap.add_argument("--ai", action="store_true"); a = ap.parse_args()
    c = con(a.db)
    ids = faltantes(c, "descripciones", "pagina_web")[: a.limit or None]
    print(f"web: {len(ids)} empresas sin pagina_web")
    for i, eid in enumerate(ids, 1):
        nombre, _ = ancla(c, eid)
        res = ddg.buscar(f"{nombre} empresa Argentina sitio oficial")
        web, host = web_de(nombre, res)
        if not web and a.ai:
            j = ddg.ai_json(f'¿Cuál es el sitio web oficial de la empresa "{nombre}" '
                            f'(Argentina)? Devolvé JSON {{"web": "..."}} o null.') or {}
            web = j.get("web"); host = ddg.host_de(web) if web else None
        logo = f"{web}/favicon.ico" if web else None    # placeholder; og:image se baja en scrape
        if web:
            upsert_fila(c, "descripciones", eid, {"pagina_web": web, "imagen_logo": logo})
            c.commit()
        print(f"[{i}/{len(ids)}] {nombre[:40]:<40} -> {web or 'sin web'}")
    print("web: listo")

if __name__ == "__main__": main()
