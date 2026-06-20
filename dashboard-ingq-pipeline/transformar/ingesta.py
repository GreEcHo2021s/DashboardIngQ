#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ingesta.py — mete fuentes nuevas en el staging (tabla `empresas`), deduplicando.

Flujo: cada fuente -> empresas (1 fila por empresa, clave de dedupe) y, si la
fuente trae web, siembra descripciones.pagina_web (el ANCLA del enriquecimiento).
Después corren los enriquecedores y al final transformar/staging_io exporta los CSV.

  python ingesta.py seed-quimica           # carga los 10 CSV de ejemplo como base
  python ingesta.py gapp                    # ../fuentes/gapp_asociados.json -> empresas
  python ingesta.py caem                    # ../fuentes/caem_asociados*.json -> empresas
  python ingesta.py iapg                    # ../fuentes/iapg_asociados.json -> empresas
"""
import argparse, json, os, re, sqlite3, sys, unicodedata
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "enriquecimiento"))
from base import con, TS, DB_DEFAULT  # noqa

HERE = os.path.dirname(os.path.abspath(__file__))
SUF = [" s.a.i.c.y f."," s.a.c.i.f."," s.a.i.c."," s.r.l."," s.a.s."," s.a.u."," s.a."," s.c.",
       " srl"," sas"," sau"," saic"," sacif"," sa"," ltda"," ltd"," llc"," inc"," corp"]

def clave(nombre):
    s = "".join(c for c in unicodedata.normalize("NFKD", nombre) if not unicodedata.combining(c)).lower()
    s = re.sub(r"\(.*?\)"," ",s); s = re.sub(r"[–—\-/|]"," ",s)
    s = " "+re.sub(r"[^a-z0-9\. ]"," ",s)+" "
    for x in SUF: s = s.replace(x," ")
    return re.sub(r"\s+"," ",s).strip()

def upsert_empresa(c, nombre, web=None):
    k = clave(nombre)
    if not k: return None
    row = c.execute("SELECT id,nombre FROM empresas WHERE clave=?", (k,)).fetchone()
    if row:
        eid = row["id"]
        if len(nombre) > len(row["nombre"]):
            c.execute("UPDATE empresas SET nombre=? WHERE id=?", (nombre, eid))
    else:
        cur = c.execute("""INSERT INTO empresas(nombre,clave,created_at,updated_at)
                          VALUES(?,?,?,?)""", (nombre, k, TS, TS)); eid = cur.lastrowid
    if web:
        d = c.execute("SELECT id,pagina_web FROM descripciones WHERE id_empresas=?", (eid,)).fetchone()
        if d and not d["pagina_web"]:
            c.execute("UPDATE descripciones SET pagina_web=? WHERE id=?", (web, d["id"]))
        elif not d:
            c.execute("""INSERT INTO descripciones(id_empresas,pagina_web,created_at,updated_at)
                         VALUES(?,?,?,?)""", (eid, web, TS, TS))
    return eid

def seed_quimica(db):
    """Carga los 10 CSV de ejemplo como base del staging (vía staging_io)."""
    sys.path.insert(0, os.path.join(HERE, "..", "transformar"))
    import staging_io
    staging_io.cargar(db, os.path.join(HERE, "..", "fuentes")).close()
    # rellena la clave de dedupe para las empresas seed
    c = con(db)
    for r in c.execute("SELECT id,nombre FROM empresas WHERE clave IS NULL").fetchall():
        c.execute("UPDATE empresas SET clave=? WHERE id=?", (clave(r["nombre"]), r["id"]))
    c.commit(); c.close()
    print("seed química cargado")

def ingest_json(db, ruta, web_key="web"):
    c = con(db)
    data = json.load(open(ruta, encoding="utf-8"))["asociados"]
    n = 0
    for a in data:
        web = a.get(web_key) or a.get("web_ddg")
        if upsert_empresa(c, a["nombre"], web): n += 1
    c.commit(); c.close()
    print(f"{os.path.basename(ruta)}: {n} empresas ingestadas/deduplicadas")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["seed-quimica", "gapp", "caem", "iapg"])
    ap.add_argument("--db", default=DB_DEFAULT)
    a = ap.parse_args()
    F = os.path.join(HERE, "..", "fuentes")
    if a.cmd == "seed-quimica": seed_quimica(a.db)
    elif a.cmd == "gapp": ingest_json(a.db, os.path.join(F, "gapp_asociados.json"))
    elif a.cmd == "caem":
        ruta = os.path.join(F, "caem_asociados.json")
        if not os.path.exists(ruta): ruta = os.path.join(F, "caem_asociados_sample.json")
        ingest_json(a.db, ruta)
    elif a.cmd == "iapg": ingest_json(a.db, os.path.join(F, "iapg_asociados.json"))

if __name__ == "__main__": main()
