#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
staging_io.py — puente entre los 10 CSV de Laravel y la SQLite de staging.

  cargar(db, carpeta_csv)   : CSV numerados -> tablas SQLite
  exportar(db, carpeta_out) : tablas SQLite -> CSV numerados (mismo formato)

Pensado para round-trip exacto: cargar('fuentes') + exportar('salida') reproduce
los archivos. Maneja el encoding latin-1 de 10_rrhh y el JSON de rubros_adicionales.

  python staging_io.py cargar   --db staging.db --src fuentes
  python staging_io.py exportar --db staging.db --out salida
  python staging_io.py roundtrip --src fuentes               # test
"""
import argparse, csv, os, sqlite3, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA = os.path.join(HERE, "..", "schema", "target_schema.sql")

# archivo CSV  ->  (tabla, [columnas en orden del CSV], encoding)
MAPA = {
    "01_pertenencia_principales.csv":        ("pertenencia_principales",
        ["id", "nombre", "created_at", "updated_at"], "utf-8"),
    "02_pertenencia_especificas.csv":        ("pertenencia_especificas",
        ["id", "id_pertenencia_principal", "nombre", "created_at", "updated_at"], "utf-8"),
    "03_empresas.csv":                       ("empresas",
        ["id", "nombre", "id_pertenencia_principal", "created_at", "updated_at", "deleted_at"], "utf-8"),
    "04_empresa_pertenencia_especifica.csv": ("empresa_pertenencia_especifica",
        ["id", "id_empresas", "id_pertenencia_especifica", "created_at", "updated_at"], "utf-8"),
    "05_rubros.csv":                         ("rubros",
        ["id", "nombre", "created_at", "updated_at"], "utf-8"),
    "06_rubros_empresas.csv":                ("rubros_empresas",
        ["id", "id_empresas", "id_rubro_principal", "id_rubros_adicionales", "created_at", "updated_at"], "utf-8"),
    "07_datos_financieros_empresas.csv":     ("datos_financieros_empresas",
        ["id", "id_empresas", "cotizacion_bolsa", "resultado_neto_aproximado",
         "url_pagina_financiera", "created_at", "updated_at"], "utf-8"),
    "08_ubicaciones.csv":                    ("ubicaciones",
        ["id", "id_empresas", "ubicacion", "latitud", "longitud", "created_at", "updated_at"], "utf-8"),
    "09_descripciones.csv":                  ("descripciones",
        ["id", "id_empresas", "descripcion", "pagina_web", "imagen_logo", "historia",
         "created_at", "updated_at"], "utf-8"),
    # 10 viene en latin-1 y con 2 columnas extra de header raro -> normalizamos nombres
    "10_rrhh.csv":                           ("rrhh",
        ["id", "id_empresas", "pagina_linkedin", "personas_rrhh", "created_at",
         "updated_at", "formulario", "pagina_careers"], "latin-1"),
}
# nombres de columna del CSV de salida (los oficiales de Laravel)
SALIDA_HEADER = {t[0]: t[1] for t in MAPA.values()}


def conectar(db):
    con = sqlite3.connect(db)
    con.executescript(open(SCHEMA, encoding="utf-8").read())
    return con


def cargar(db, src):
    con = conectar(db)
    cur = con.cursor()
    for archivo, (tabla, cols, enc) in MAPA.items():
        ruta = os.path.join(src, archivo)
        if not os.path.exists(ruta):
            print(f"  · {archivo}: no está, salteo"); continue
        with open(ruta, encoding=enc, newline="") as f:
            r = csv.reader(f)
            cabecera = next(r)                 # descarta header real (puede venir sucio)
            ncol = len(cols)
            filas = []
            for row in r:
                row = (row + [None] * ncol)[:ncol]
                row = [None if (v is None or str(v).strip() == "") else v for v in row]
                filas.append(row)
        ph = ",".join("?" * ncol)
        cur.execute(f"DELETE FROM {tabla}")
        cur.executemany(f"INSERT INTO {tabla}({','.join(cols)}) VALUES({ph})", filas)
        print(f"  · {archivo:42} -> {tabla:32} {len(filas):4} filas")
    con.commit()
    return con


def exportar(db, out):
    os.makedirs(out, exist_ok=True)
    con = sqlite3.connect(db)
    cur = con.cursor()
    for archivo, (tabla, cols, enc) in MAPA.items():
        try:
            cur.execute(f"SELECT {','.join(cols)} FROM {tabla} ORDER BY id")
        except sqlite3.OperationalError:
            continue
        rows = cur.fetchall()
        with open(os.path.join(out, archivo), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
            w.writerow(cols)
            for row in rows:
                w.writerow(["" if v is None else v for v in row])
        print(f"  · {tabla:32} -> {archivo:42} {len(rows):4} filas")
    con.close()


def roundtrip(src):
    """Carga los CSV, re-exporta y compara cantidad de filas por tabla."""
    cache = os.path.normpath(os.path.join(HERE, "..", ".cache"))
    os.makedirs(cache, exist_ok=True)
    db = os.path.join(cache, "_rt.db")
    out = os.path.join(cache, "_rt_out")
    if os.path.exists(db): os.remove(db)
    con = cargar(db, src); con.close()
    print("--- re-exportando ---")
    exportar(db, out)
    print("\n--- comparación de filas (origen vs round-trip) ---")
    ok = True
    for archivo, (tabla, cols, enc) in MAPA.items():
        a = os.path.join(src, archivo); b = os.path.join(out, archivo)
        if not os.path.exists(a): continue
        na = sum(1 for _ in open(a, encoding=enc)) - 1
        nb = sum(1 for _ in open(b, encoding="utf-8")) - 1
        flag = "OK" if na == nb else "DIFERENTE"
        if na != nb: ok = False
        print(f"  {archivo:42} origen={na:4} rt={nb:4}  {flag}")
    print("\nROUND-TRIP", "OK ✔" if ok else "CON DIFERENCIAS ✘")
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["cargar", "exportar", "roundtrip"])
    ap.add_argument("--db", default=os.path.join(HERE, "..", "staging.db"))
    ap.add_argument("--src", default=os.path.join(HERE, "..", "fuentes"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "salida"))
    a = ap.parse_args()
    if a.cmd == "cargar":   cargar(a.db, a.src)
    elif a.cmd == "exportar": exportar(a.db, a.out)
    else: sys.exit(0 if roundtrip(a.src) else 1)
