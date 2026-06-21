#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ingesta_xlsx_quimica.py — ingesta empresas_relevantes_con_busquedas_rrhh(1).xlsx en staging.db.

Lee 1730 empresas del sector químico/industrial argentino y hace upsert en staging.db:
  - empresas (deduplicando por clave normalizada)
  - descripciones (texto de actividad)
  - ubicaciones (ciudad + provincia)
  - rubros_empresas (asignación por palabras clave)
  - empresa_pertenencia_especifica + empresas.id_pertenencia_principal

Los linkedin del xlsx son URLs de búsqueda, no perfiles — se descartan.

  python ingesta_xlsx_quimica.py [--db staging.db] [--dry-run] [--limit N]
"""
import argparse, json, os, re, sys, unicodedata
import openpyxl

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "enriquecimiento"))
from base import con, TS, DB_DEFAULT  # noqa

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "fuentes", "empresas_relevantes_con_busquedas_rrhh(1).xlsx")
SHEET = "empresas_relevantes_con_busqued"

SUF = [" s.a.i.c.y f."," s.a.c.i.f."," s.a.i.c."," s.r.l."," s.a.s."," s.a.u."," s.a."," s.c.",
       " srl"," sas"," sau"," saic"," sacif"," sa"," ltda"," ltd"," llc"," inc"," corp"," sca",
       " scsa"," s.c.a."]

def clave(nombre):
    s = "".join(c for c in unicodedata.normalize("NFKD", nombre) if not unicodedata.combining(c)).lower()
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"[–—\-/|]", " ", s)
    s = " " + re.sub(r"[^a-z0-9\. ]", " ", s) + " "
    for x in SUF:
        s = s.replace(x, " ")
    return re.sub(r"\s+", " ", s).strip()


# ── Rubros química (ids 1-20) ─────────────────────────────────────────────────
# Orden: el primero que matchea sobre (nombre + descripcion) gana como principal.
REGLAS_RUBRO_Q = [
    (r'\bgas\b|gases\s+ind|gas\s+ind|gas\s+med',               8,  []),    # Gases Industriales
    (r'\bpetroquim',                                             1,  [4]),   # Petroquímica
    (r'\bpolimero|polímero|pvc\b|policloruro|polietilen|polipropil|poliestirence', 3, []),
    (r'\bplastico|plástico|envase.*plast|film.*plast',          3,  []),    # Polímeros y Plásticos
    (r'\bagroquim|agroquím|fitosanitari|herbicida|fungicida|insecticida|plaguicida', 14, []),
    (r'\bexplosiv',                                             10,  []),    # Explosivos
    (r'\blubricante|aceite\s+min|lubricaci',                   13,  []),    # Lubricantes
    (r'\bpapel\b|celulosa|cartulina|carton\b|cartón\b',        16,  []),    # Papel y Celulosa
    (r'\bmetal[úu]rgic|aleaci[oó]n|siderur|acero|aluminio|zinc|cobre.*industria', 17, []),
    (r'\bagua\b.*trat|trat.*agua|efluente|residual|saneamient|potabiliz', 9, []),
    (r'\baroma|fragancia|esencia.*quim|sabor.*quim|flavor',    15,  []),    # Aromas
    (r'\badhesivo|sellante|pegamento',                         12,  []),    # Adhesivos
    (r'\brefrigerante|gas\s+licuado|gas\s+fluor',             18,  []),    # Refrigerantes
    (r'\bfarmac[eé]utic|biotecnolog|biolog.*molec|biomed',    19,  []),    # Bioq / Farmacéutica
    (r'\balimento.*quim|quim.*alimento|biod[ié]sel|bioetanol|bioenergia|bioenerg[íi]a', 19, []),
    (r'\bconstrucci[oó]n.*quim|quim.*construcci|cemento|hormig[oó]n|revestim', 20, []),
    (r'\bclorosoda|cloro.*soda|soda.*cloro|\bcloro\b.*quim|cloruro', 7, []),
    (r'\bazufre|sulfuro|sulfat',                               6,  []),     # Azufre
    (r'\baditivo.*plast|plast.*aditivo|aditivo.*polim',       5,  []),     # Aditivos plásticos
    (r'\benergi[ia]\b|combustible|hidrocarb|petrol',          4,  []),     # Energía/Hidrocarburos
]
RUBRO_DEFAULT_Q = 2  # Química Industrial


def asignar_rubro_q(nombre, descripcion):
    texto = ((nombre or "") + " " + (descripcion or "")).lower()
    for patron, rid, _adic in REGLAS_RUBRO_Q:
        if re.search(patron, texto):
            return rid, []
    return RUBRO_DEFAULT_Q, []


# ── Pertenencia química ────────────────────────────────────────────────────────
MULTI_Q = {
    'air liquide','air products','akzonobel','basf','bayer','bp','brenntag',
    'cabot','celanese','chevron','clariant','covestro','croda','cytec',
    'dow','dupont','eastman','ecolab','evonik','exxon','ge water',
    'henkel','honeywell','huntsman','imerys','ineos','johnson matthey',
    'kemira','lanxess','linde','lyondell','merck','messer','mobil',
    'monsanto','nouryon','omnova','olin','ppg','praxair','repsol',
    'rhodia','rohm','sabic','shell','sika','solvay','syngenta',
    'total','tosoh','trelleborg','ube','univar','veolia','wacker',
}
ESTATALES_Q = {
    'inti ', 'inti\b', 'invap', 'conicet', 'cnea ', 'senasa',
}


def clasificar_pertenencia_q(nombre):
    n = nombre.lower()
    for e in ESTATALES_Q:
        if re.search(e, n):
            return 3, 3  # Estatal / mayoría estatal
    for m in MULTI_Q:
        if m in n:
            return 2, 1  # Multinacional / subsidiaria
    if re.search(r'\bs\.?a\.?u\.?\b', n):
        return 2, 1       # SAU → subsidiaria unipersonal
    if re.search(r'\bs\.?r\.?l\.?\b|\bsrl\b', n):
        return 1, 4       # SRL → pyme nacional
    if re.search(r'\b(argentina|arg)\b', n):
        return 1, 2       # SA con "Argentina" → nacional
    return 1, 2           # default privada SA nacional


def limpiar_ciudad(ciudad):
    """'Pilar 1629 (C)' → 'Pilar'; 'General Rodriguez 1748 (C)' → 'General Rodriguez'."""
    if not ciudad:
        return ""
    # Quita CP (3-5 dígitos) y calificador opcional al final
    c = re.sub(r'\s+\d{3,5}\s*\(?[A-Z]?\)?$', '', str(ciudad)).strip()
    # Si lo que queda es puro número (dirección, no ciudad), descartar
    if re.match(r'^\d+$', c):
        return ""
    return c


def nombre_corto(nombre):
    """Quita la aclaración entre paréntesis del nombre."""
    return re.sub(r'\s*\(.*', '', nombre).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_DEFAULT)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()

    c = con(a.db)
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    ws = wb[SHEET]
    headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]

    nuevas = existentes = sin_clave = 0
    for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 1):
        if a.limit and i > a.limit:
            break
        r = dict(zip(headers, row))
        nombre_raw = (r.get("nombre") or "").strip()
        if not nombre_raw:
            continue

        nomb = nombre_corto(nombre_raw)
        k = clave(nomb)
        if not k:
            sin_clave += 1
            continue

        # ── Empresa ──────────────────────────────────────────────────────────
        row_e = c.execute("SELECT id, nombre FROM empresas WHERE clave=?", (k,)).fetchone()
        if row_e:
            eid = row_e["id"]
            if len(nomb) > len(row_e["nombre"]):
                if not a.dry_run:
                    c.execute("UPDATE empresas SET nombre=? WHERE id=?", (nomb, eid))
            existentes += 1
        else:
            if not a.dry_run:
                cur = c.execute(
                    "INSERT INTO empresas(nombre,clave,created_at,updated_at) VALUES(?,?,?,?)",
                    (nomb, k, TS, TS)
                )
                eid = cur.lastrowid
            else:
                eid = -1
            nuevas += 1

        if a.dry_run:
            continue

        # ── Descripción ───────────────────────────────────────────────────────
        desc = (r.get("descripcion") or "").strip()
        if desc:
            d = c.execute("SELECT id, descripcion FROM descripciones WHERE id_empresas=?", (eid,)).fetchone()
            if d:
                if not d["descripcion"]:
                    c.execute("UPDATE descripciones SET descripcion=?,updated_at=? WHERE id=?",
                              (desc, TS, d["id"]))
            else:
                c.execute(
                    "INSERT INTO descripciones(id_empresas,descripcion,created_at,updated_at) VALUES(?,?,?,?)",
                    (eid, desc, TS, TS)
                )

        # ── Ubicación ────────────────────────────────────────────────────────
        prov = (r.get("provincia") or "").strip()
        ciud = limpiar_ciudad(r.get("ciudad"))
        if prov or ciud:
            texto_ub = (ciud + ", " + prov) if ciud else prov
            ub = c.execute("SELECT id FROM ubicaciones WHERE id_empresas=?", (eid,)).fetchone()
            if not ub:
                c.execute(
                    "INSERT INTO ubicaciones(id_empresas,ubicacion,created_at,updated_at) VALUES(?,?,?,?)",
                    (eid, texto_ub, TS, TS)
                )

        # ── Rubro ────────────────────────────────────────────────────────────
        rub = c.execute("SELECT id FROM rubros_empresas WHERE id_empresas=?", (eid,)).fetchone()
        if not rub:
            id_rub, adic = asignar_rubro_q(nomb, desc)
            c.execute(
                "INSERT INTO rubros_empresas(id_empresas,id_rubro_principal,id_rubros_adicionales,created_at,updated_at) "
                "VALUES(?,?,?,?,?)",
                (eid, id_rub, json.dumps(adic), TS, TS)
            )

        # ── Pertenencia ───────────────────────────────────────────────────────
        ppal, esp = clasificar_pertenencia_q(nomb)
        c.execute(
            "UPDATE empresas SET id_pertenencia_principal=COALESCE(id_pertenencia_principal,?),updated_at=? WHERE id=?",
            (ppal, TS, eid)
        )
        ya = c.execute(
            "SELECT 1 FROM empresa_pertenencia_especifica WHERE id_empresas=? AND id_pertenencia_especifica=?",
            (eid, esp)
        ).fetchone()
        if not ya:
            c.execute(
                "INSERT INTO empresa_pertenencia_especifica(id_empresas,id_pertenencia_especifica,created_at,updated_at) "
                "VALUES(?,?,?,?)",
                (eid, esp, TS, TS)
            )

    if not a.dry_run:
        c.commit()

    total = c.execute("SELECT COUNT(*) FROM empresas").fetchone()[0]
    print(f"Nuevas: {nuevas} | Existentes/dedup: {existentes} | Sin clave: {sin_clave}")
    print(f"Total empresas en staging.db: {total}")

if __name__ == "__main__":
    main()
