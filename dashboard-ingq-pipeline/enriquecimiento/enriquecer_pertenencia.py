#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
enriquecer_pertenencia.py — clasifica la pertenencia (origen/propiedad) de cada
empresa eligiendo del vocabulario FIJO del proyecto:

  - principal  : pertenencia_principales (Privada Nacional / Multinacional / Estatal)
  - especifica : pertenencia_especificas (Subsidiaria de multinacional, S.A. nacional, ...)

Como es interpretación y se equivoca, esta etapa:
  1) deja la mejor apuesta en la base (sin pisar lo cargado a mano), y
  2) escribe SIEMPRE ../salida/revision_pertenencia.csv con confianza + motivo,
     para que después lo normalices con tu propio script de criterios.

  python enriquecer_pertenencia.py --db staging.db --ai          # clasifica + revisión
  python enriquecer_pertenencia.py --db staging.db --ai --solo-revision   # NO toca la DB
"""
import argparse, csv, os
import ddg_client as ddg
from base import con, ancla, DB_DEFAULT, TS

SALIDA = os.path.join(os.path.dirname(__file__), "..", "salida")

def catalogos(c):
    pri = {r["id"]: r["nombre"] for r in c.execute("SELECT id,nombre FROM pertenencia_principales")}
    esp = {r["id"]: (r["nombre"], r["id_pertenencia_principal"])
           for r in c.execute("SELECT id,nombre,id_pertenencia_principal FROM pertenencia_especificas")}
    return pri, esp

def heuristica(nombre, pri, esp):
    """Fallback mínimo sin LLM: pistas por sufijo del nombre. Confianza baja."""
    n = nombre.upper()
    if "S.A.U" in n or "SAU" in n:               # sociedad anónima unipersonal -> suele ser subsidiaria
        for eid, (nom, _) in esp.items():
            if "subsidiaria" in nom.lower(): return None, eid, "baja", "sufijo SAU"
    return None, None, "baja", "sin pista"

def clasificar(nombre, desc, pri, esp):
    lista_p = "; ".join(f"{k}={v}" for k, v in pri.items())
    lista_e = "; ".join(f"{k}={v[0]}" for k, v in esp.items())
    prompt = (f'Empresa argentina: "{nombre}". '
              f'{("Descripción: " + desc) if desc else ""}\n'
              f'Clasificá su PERTENENCIA eligiendo SOLO de estos catálogos.\n'
              f'Principales (id=nombre): {lista_p}\n'
              f'Específicas (id=nombre): {lista_e}\n'
              f'Devolvé JSON: {{"principal": id, "especifica": id, '
              f'"confianza": "alta|media|baja", "motivo": "breve"}}.')
    j = ddg.ai_json(prompt) or {}
    return (j.get("principal"), j.get("especifica"),
            j.get("confianza", "baja"), j.get("motivo", ""))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_DEFAULT); ap.add_argument("--limit", type=int)
    ap.add_argument("--ai", action="store_true")
    ap.add_argument("--solo-revision", action="store_true")
    a = ap.parse_args()
    c = con(a.db); pri, esp = catalogos(c)
    ids = [r["id"] for r in c.execute(
        "SELECT id FROM empresas WHERE id_pertenencia_principal IS NULL ORDER BY id")]
    ids = ids[: a.limit or None]
    print(f"pertenencia: {len(ids)} empresas sin clasificar | "
          f"principales={len(pri)} específicas={len(esp)}")

    os.makedirs(SALIDA, exist_ok=True)
    rev = open(os.path.join(SALIDA, "revision_pertenencia.csv"), "w", encoding="utf-8", newline="")
    w = csv.writer(rev)
    w.writerow(["id_empresa", "nombre", "principal_id", "especifica_id", "confianza", "motivo"])

    for i, eid in enumerate(ids, 1):
        nombre, _ = ancla(c, eid)
        d = c.execute("SELECT descripcion FROM descripciones WHERE id_empresas=?", (eid,)).fetchone()
        desc = d["descripcion"] if d else None
        if a.ai:
            p, e, conf, motivo = clasificar(nombre, desc, pri, esp)
        else:
            p, e, conf, motivo = heuristica(nombre, pri, esp)
        # coherencia: la específica debe colgar de la principal elegida
        if e in esp and p and esp[e][1] != p:
            p = esp[e][1]
        w.writerow([eid, nombre, p, e, conf, motivo])

        if not a.solo_revision:
            if p:
                c.execute("""UPDATE empresas SET id_pertenencia_principal=COALESCE(id_pertenencia_principal,?),
                             updated_at=? WHERE id=?""", (p, TS, eid))
            if e:
                ya = c.execute("""SELECT 1 FROM empresa_pertenencia_especifica
                                  WHERE id_empresas=? AND id_pertenencia_especifica=?""", (eid, e)).fetchone()
                if not ya:
                    c.execute("""INSERT INTO empresa_pertenencia_especifica
                                 (id_empresas,id_pertenencia_especifica,created_at,updated_at)
                                 VALUES(?,?,?,?)""", (eid, e, TS, TS))
            c.commit()
        print(f"[{i}/{len(ids)}] {nombre[:36]:<36} ppal={p} esp={e} ({conf})")

    rev.close()
    print(f"pertenencia: listo | revisión -> salida/revision_pertenencia.csv")

if __name__ == "__main__": main()
