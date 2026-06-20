#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""enriquecer_rubros.py — asigna id_rubro_principal + id_rubros_adicionales (JSON)
   eligiendo del catálogo `rubros` (tabla 05). Sin AI usa match por palabra clave
   sobre la descripción; con --ai deja que el modelo elija del catálogo."""
import argparse, json, re
import ddg_client as ddg
from base import con, ancla, upsert_fila, DB_DEFAULT
from base import faltantes

def catalogo(c):
    return {r["id"]: r["nombre"] for r in c.execute("SELECT id,nombre FROM rubros")}

def por_keyword(desc, cat):
    if not desc: return None, []
    d = desc.lower(); hits = [rid for rid, n in cat.items()
                              if any(w in d for w in n.lower().split("/")[0].split())]
    return (hits[0], hits[1:]) if hits else (None, [])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_DEFAULT); ap.add_argument("--limit", type=int)
    ap.add_argument("--ai", action="store_true"); a = ap.parse_args()
    c = con(a.db); cat = catalogo(c)
    ids = faltantes(c, "rubros_empresas", "id_rubro_principal")[: a.limit or None]
    print(f"rubros: {len(ids)} empresas sin rubro | catálogo={len(cat)} rubros")
    for i, eid in enumerate(ids, 1):
        nombre, _ = ancla(c, eid)
        d = c.execute("SELECT descripcion FROM descripciones WHERE id_empresas=?", (eid,)).fetchone()
        desc = d["descripcion"] if d else None
        principal, adic = por_keyword(desc, cat)
        if not principal and a.ai:
            lista = "; ".join(f"{k}={v}" for k, v in cat.items())
            j = ddg.ai_json(f'Empresa "{nombre}". Rubros disponibles (id=nombre): {lista}. '
                            f'Elegí 1 principal y hasta 3 adicionales. JSON '
                            f'{{"principal": id, "adicionales": [ids]}}.') or {}
            principal = j.get("principal"); adic = j.get("adicionales", []) or []
        if principal:
            upsert_fila(c, "rubros_empresas", eid,
                        {"id_rubro_principal": principal,
                         "id_rubros_adicionales": json.dumps(adic)})
            c.commit()
        print(f"[{i}/{len(ids)}] {nombre[:38]:<38} -> ppal={principal} adic={adic}")
    print("rubros: listo")

if __name__ == "__main__": main()
