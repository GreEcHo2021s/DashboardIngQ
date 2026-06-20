#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
base.py — utilidades compartidas por los enriquecedores.

Idea central (lo que pediste): la 'pagina_web' de descripciones (09) + la
identidad de empresas (03) son el ANCLA. Cada enriquecedor:
  - toma las empresas que les falta SU dato,
  - usa el ancla (web/nombre) para buscar en DuckDuckGo,
  - escribe SOLO en su tabla,
  - es resumible (re-correr saltea lo ya hecho).
"""
import os, sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
DB_DEFAULT = os.path.join(HERE, "..", "staging.db")
TS = "2025-01-01 00:00:00"

def con(db=DB_DEFAULT):
    c = sqlite3.connect(db); c.row_factory = sqlite3.Row
    c.executescript(open(os.path.join(HERE, "..", "schema", "target_schema.sql")).read())
    return c

def ancla(c, id_empresa):
    """Devuelve (nombre, pagina_web|None) para buscar."""
    e = c.execute("SELECT nombre FROM empresas WHERE id=?", (id_empresa,)).fetchone()
    d = c.execute("SELECT pagina_web FROM descripciones WHERE id_empresas=?",
                  (id_empresa,)).fetchone()
    web = d["pagina_web"] if d and d["pagina_web"] else None
    return (e["nombre"] if e else None), web

def upsert_fila(c, tabla, id_empresa, campos):
    """Inserta o actualiza la fila de una tabla 1:1 por id_empresas, sin pisar lo que ya hay."""
    row = c.execute(f"SELECT id FROM {tabla} WHERE id_empresas=?", (id_empresa,)).fetchone()
    if row:
        sets = ", ".join(f"{k}=COALESCE({k},?)" for k in campos)
        c.execute(f"UPDATE {tabla} SET {sets}, updated_at=? WHERE id_empresas=?",
                  (*campos.values(), TS, id_empresa))
    else:
        cols = ["id_empresas"] + list(campos) + ["created_at", "updated_at"]
        vals = [id_empresa] + list(campos.values()) + [TS, TS]
        c.execute(f"INSERT INTO {tabla}({','.join(cols)}) VALUES({','.join('?'*len(cols))})", vals)

def faltantes(c, tabla, columna):
    """ids de empresa donde 'columna' está vacía o no existe la fila."""
    return [r["id"] for r in c.execute(f"""
        SELECT e.id FROM empresas e
        LEFT JOIN {tabla} t ON t.id_empresas=e.id
        WHERE t.id IS NULL OR t.{columna} IS NULL OR t.{columna}=''
        ORDER BY e.id""")]
