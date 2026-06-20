#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""enriquecer_financiero.py — cotizacion_bolsa, url_pagina_financiera, resultado_neto.
   El resultado_neto sólo se completa con --ai (requiere interpretación)."""
import argparse
import ddg_client as ddg
from base import con, ancla, upsert_fila, faltantes, DB_DEFAULT

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_DEFAULT); ap.add_argument("--limit", type=int)
    ap.add_argument("--ai", action="store_true"); a = ap.parse_args()
    c = con(a.db)
    ids = faltantes(c, "datos_financieros_empresas", "url_pagina_financiera")[: a.limit or None]
    print(f"financiero: {len(ids)} empresas sin datos")
    for i, eid in enumerate(ids, 1):
        nombre, web = ancla(c, eid)
        res = ddg.buscar(f"{nombre} investor relations OR relación inversores OR balance")
        url = next((r["href"] for r in res if not ddg.es_agregador(r.get("href"))), None)
        campos = {"url_pagina_financiera": url}
        if a.ai:
            j = ddg.ai_json(f'Empresa "{nombre}" (Argentina). Devolvé JSON con '
                            f'{{"cotiza_bolsa": 0|1, "resultado_neto": "texto o null"}}.') or {}
            if "cotiza_bolsa" in j: campos["cotizacion_bolsa"] = int(bool(j["cotiza_bolsa"]))
            if j.get("resultado_neto"): campos["resultado_neto_aproximado"] = str(j["resultado_neto"])
        upsert_fila(c, "datos_financieros_empresas", eid, campos); c.commit()
        print(f"[{i}/{len(ids)}] {nombre[:40]:<40} -> {url or 'sin url'}")
    print("financiero: listo")

if __name__ == "__main__": main()
