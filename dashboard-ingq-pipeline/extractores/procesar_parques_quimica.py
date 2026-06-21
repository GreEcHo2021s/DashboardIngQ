#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
procesar_parques_quimica.py
===========================
Lee empresas_filtradas_industria_quimica_1_.xlsx (236 empresas),
busca cada una en DuckDuckGo, y produce los 10 CSV del formato Laravel.

ETAPAS (corribles por separado con --etapa):
  1  leer_xlsx      -> .cache/parques_empresas.json   (sin red)
  2  buscar_ddg     -> .cache/parques_ddg.json         (DDG por empresa, resumible)
  3  generar_csvs   -> salida/01..10.csv                (sin red, usa el cache)

  python procesar_parques_quimica.py                     # corre las 3 en secuencia
  python procesar_parques_quimica.py --etapa 1           # solo leer el xlsx
  python procesar_parques_quimica.py --etapa 2           # solo buscar DDG (resumible)
  python procesar_parques_quimica.py --etapa 2 --limite 10   # primeras 10 (debug)
  python procesar_parques_quimica.py --etapa 3           # solo generar CSVs del cache

Instalación:
  pip install openpyxl ddgs requests
"""

import argparse, csv, json, os, re, time, unicodedata
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "fuentes", "empresas_filtradas_industria_quimica_1_.xlsx")
CACHE_DIR = os.path.join(HERE, ".cache")
CACHE_EMPRESAS = os.path.join(CACHE_DIR, "parques_empresas.json")
CACHE_DDG = os.path.join(CACHE_DIR, "parques_ddg.json")
SALIDA = os.path.join(HERE, "salida")
TS = "2025-01-01 00:00:00"

# ─────────────────────────────────────────────────────────────────────────────
# MAPA: categoría xlsx -> (id_rubro_principal, [ids_adicionales]) del 05_rubros.csv
# ─────────────────────────────────────────────────────────────────────────────
RUBRO_MAP = {
    "Agroquimica / Bioinsumos / Semillas":      (14, [11]),
    "Alimentos / Bebidas / Tabaco":             (19, [11]),
    "Plasticos / Polimeros":                    (3,  [5]),
    "Metalurgia con quimica":                   (17, [2]),
    "Textil":                                   (11, []),
    "Cemento / Hormigon / Premoldeados":        (20, [2]),
    "Petroleo / Gas / Combustibles":            (4,  [1]),
    "Quimica / Petroquimica":                   (1,  [2]),
    "Caucho / Goma":                            (3,  [5]),
    "Vidrio / Ceramica":                        (20, []),
    "Aluminio":                                 (17, []),
    "Mineria / Procesamiento mineral":          (17, [2]),
    "Farma / Cosmetica / Veterinaria / Biotech":(11, [19]),
    "Tratamiento aguas / Ambiental / Residuos": (9,  []),
    "Baterias / Electroquimica":                (5,  [2]),
    "Papel / Celulosa / Tableros":              (16, []),
    "Pinturas / Recubrimientos / Tintas":       (11, [12]),
    "Automotriz (pintura/proceso)":             (11, [13]),
    "Energia (generacion)":                     (4,  []),
}

# pertenencia: heurística rápida por nombre (sin LLM)
# principal: 1=Privada Nacional, 2=Multinacional, 3=Estatal
MULTI_KEYWORDS = ["3M", "ABB", "BASF", "Bayer", "British", "Dow", "DuPont",
                  "Evonik", "Henkel", "Linde", "Novozymes", "Rhodia", "Solvay",
                  "Total", "Dow", "SABIC", "Clariant", "Lanxess", "Sika",
                  "AkzoNobel", "Huntsman", "Covestro", "Wacker", "Celanese"]
ESTATAL_KEYWORDS = ["YPF", "Nucleoeléctrica", "INVAP", "IMPSA"]

def guess_pertenencia(nombre):
    n = nombre.upper()
    if any(k.upper() in n for k in ESTATAL_KEYWORDS): return 3, 3   # estatal
    if any(k.upper() in n for k in MULTI_KEYWORDS):   return 2, 1   # multinacional, subsidiaria
    return 1, 2  # Privada Nacional, Sociedad Anónima nacional por defecto


# ─────────────────────────────────────────────────────────────────────────────
# ETAPA 1 — leer el xlsx
# ─────────────────────────────────────────────────────────────────────────────
def etapa1_leer(xlsx=XLSX):
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, data_only=True)
    ws = wb["Empresas filtradas"]
    rows = list(ws.iter_rows(values_only=True))[1:]  # sin header
    empresas = []
    for i, (nombre, cat, nota) in enumerate(rows, 1):
        if not nombre: continue
        empresas.append({
            "id_xlsx": i,
            "nombre": str(nombre).strip(),
            "categoria": str(cat).strip() if cat else "",
            "nota": str(nota).strip() if nota else "",
        })
    os.makedirs(CACHE_DIR, exist_ok=True)
    json.dump(empresas, open(CACHE_EMPRESAS, "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"[etapa 1] {len(empresas)} empresas leídas -> {CACHE_EMPRESAS}")
    return empresas


# ─────────────────────────────────────────────────────────────────────────────
# ETAPA 2 — búsqueda DDG (resumible: saltea lo ya buscado)
# ─────────────────────────────────────────────────────────────────────────────
AGREGADORES = ("linkedin.com", "facebook.com", "instagram.com", "wikipedia.org",
               "guiaempresas", "cylex", "opencorporates", "zoominfo", "apollo.io",
               "europages", "mercadolibre", "twitter.com", "x.com", "volza.com",
               "dnb.com", "rocketreach.co", "paginas", "yellowpages", "infobel")
RX_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
PROVINCIAS = ["Buenos Aires", "Ciudad Autónoma de Buenos Aires", "CABA",
              "Catamarca", "Chaco", "Chubut", "Córdoba", "Corrientes",
              "Entre Ríos", "Formosa", "Jujuy", "La Pampa", "La Rioja",
              "Mendoza", "Misiones", "Neuquén", "Río Negro", "Salta",
              "San Juan", "San Luis", "Santa Cruz", "Santa Fe",
              "Santiago del Estero", "Tierra del Fuego", "Tucumán"]

def host(url):
    return re.sub(r"^https?://(www\.)?", "", url or "").split("/")[0].lower()

def es_agr(url):
    h = host(url)
    return any(a in h for a in AGREGADORES)

def extraer_de_resultados(nombre, resultados):
    """Extrae web, email, provincia de los snippets de DDG."""
    toks = [t for t in re.split(r"\W+", nombre.lower()) if len(t) > 3][:3]
    web = email = provincia = None
    for r in resultados:
        href = r.get("href") or ""
        body = r.get("body") or ""
        h = host(href)
        if not web and h and not es_agr(href):
            if any(t in h for t in toks) or any(t in body.lower() for t in toks[:1]):
                web = f"https://{h}"
        if not email:
            m = RX_EMAIL.search(body)
            if m and not es_agr(m.group()):
                email = m.group()
        if not provincia:
            texto = (r.get("title", "") or "") + " " + body
            for p in PROVINCIAS:
                if p.lower() in texto.lower():
                    provincia = p; break
    return web, email, provincia

def ddg_buscar(query, n=8, region="ar-es", pausa=2.0):
    from ddgs import DDGS
    with DDGS() as d:
        res = list(d.text(query, region=region, max_results=n))
    time.sleep(pausa)
    return res

def etapa2_buscar(limite=None, pausa=2.0):
    empresas = json.load(open(CACHE_EMPRESAS, encoding="utf-8"))
    # cargo cache existente para no repetir
    cache = {}
    if os.path.exists(CACHE_DDG):
        cache = json.load(open(CACHE_DDG, encoding="utf-8"))

    pendientes = [e for e in empresas if e["nombre"] not in cache]
    if limite: pendientes = pendientes[:limite]
    total = len(pendientes)
    print(f"[etapa 2] {total} empresas a buscar (ya cacheadas: {len(cache)})")

    errores = 0
    for i, e in enumerate(pendientes, 1):
        nombre = e["nombre"]
        try:
            res = ddg_buscar(f"{nombre} empresa Argentina sitio web", pausa=pausa)
            web, email, provincia = extraer_de_resultados(nombre, res)

            # segunda búsqueda para confirmar web si no la encontró con tokens
            if not web:
                res2 = ddg_buscar(f'"{nombre}" Argentina contacto', pausa=pausa)
                web, email2, provincia2 = extraer_de_resultados(nombre, res2)
                if not email and email2: email = email2
                if not provincia and provincia2: provincia = provincia2

            cache[nombre] = {
                "web": web, "email": email, "provincia": provincia,
                "snippets": [(r.get("title"), r.get("href")) for r in res[:3]]
            }
            json.dump(cache, open(CACHE_DDG, "w", encoding="utf-8"),
                      ensure_ascii=False, indent=2)
            estado = f"web={'✔' if web else '✗'} mail={'✔' if email else '✗'} prov={'✔' if provincia else '✗'}"
            print(f"  [{i:3}/{total}] {nombre[:42]:<42} {estado}")
        except Exception as ex:
            errores += 1
            print(f"  [{i:3}/{total}] ERROR {nombre}: {ex}")
            cache[nombre] = {"web": None, "email": None, "provincia": None, "error": str(ex)}
            json.dump(cache, open(CACHE_DDG, "w", encoding="utf-8"),
                      ensure_ascii=False, indent=2)

    # reporte final
    tiene_web   = sum(1 for v in cache.values() if v.get("web"))
    tiene_mail  = sum(1 for v in cache.values() if v.get("email"))
    tiene_prov  = sum(1 for v in cache.values() if v.get("provincia"))
    n = len(cache)
    print(f"\n[etapa 2] listo | web={tiene_web}/{n}  mail={tiene_mail}/{n}  "
          f"prov={tiene_prov}/{n}  errores={errores}")


# ─────────────────────────────────────────────────────────────────────────────
# ETAPA 3 — generar los 10 CSV
# ─────────────────────────────────────────────────────────────────────────────
def clave_dedupe(nombre):
    s = "".join(c for c in unicodedata.normalize("NFKD", nombre)
                if not unicodedata.combining(c)).lower()
    s = re.sub(r"\(.*?\)", " ", s)
    s = " " + re.sub(r"[^a-z0-9\. ]", " ", s) + " "
    for suf in [" s.a.i.c.y f."," s.a.c.i.f."," s.a.i.c."," s.r.l."," s.a.u.",
                " s.a."," srl"," sas"," sau"," saic"," sa "," ltda"," ltd"]:
        s = s.replace(suf, " ")
    return re.sub(r"\s+", " ", s).strip()

def leer_csv_existente(ruta, enc=None):
    if not os.path.exists(ruta): return []
    # 10_rrhh viene en latin-1
    if enc is None:
        enc = "latin-1" if "rrhh" in ruta else "utf-8"
    rows = list(csv.DictReader(open(ruta, encoding=enc)))
    # normalizar nombres de columna raros (10_rrhh tiene headers con encoding sucio)
    if rows and any("\x00" in k or "carrers" in k.lower() for k in rows[0]):
        filas_limpias = []
        for r in rows:
            filas_limpias.append({k.strip().lower().replace(" ","_"): v for k,v in r.items()})
        return filas_limpias
    return rows

def max_id(rows, col="id"):
    ids = [int(r[col]) for r in rows if r.get(col) and str(r[col]).isdigit()]
    return max(ids) if ids else 0

def guardar_csv(ruta, cabecera, filas):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(cabecera)
        for fila in filas: w.writerow(fila)

def etapa3_generar():
    empresas = json.load(open(CACHE_EMPRESAS, encoding="utf-8"))
    ddg_data = json.load(open(CACHE_DDG, encoding="utf-8")) if os.path.exists(CACHE_DDG) else {}

    # ── leer tablas base (del ejemplo químico, que ya tiene 73 filas) ──────
    def csv_path(n): return os.path.join(HERE, "fuentes", n)
    emp_base   = leer_csv_existente(csv_path("03_empresas.csv"))
    desc_base  = leer_csv_existente(csv_path("09_descripciones.csv"))
    ubic_base  = leer_csv_existente(csv_path("08_ubicaciones.csv"))
    rrhh_base  = leer_csv_existente(csv_path("10_rrhh.csv"))
    # 10_rrhh tiene headers con nombres originales (latin-1 decodificado)
    RRHH_FORM = "Formulario"; RRHH_CAR = "Página carrers"
    fin_base   = leer_csv_existente(csv_path("07_datos_financieros_empresas.csv"))
    rub_e_base = leer_csv_existente(csv_path("06_rubros_empresas.csv"))
    pert_base  = leer_csv_existente(csv_path("04_empresa_pertenencia_especifica.csv"))

    # clave -> id_empresa existentes (para deduplicar)
    claves_existentes = {clave_dedupe(r["nombre"]): int(r["id"])
                         for r in emp_base if r.get("nombre")}
    next_emp  = max_id(emp_base) + 1
    next_desc = max_id(desc_base) + 1
    next_ubic = max_id(ubic_base) + 1
    max_id_rrhh = max((int(r["id"]) for r in rrhh_base if r.get("id") and str(r["id"]).isdigit()), default=0)
    next_rrhh = max_id_rrhh + 1
    next_fin  = max_id(fin_base) + 1
    next_re   = max_id(rub_e_base) + 1
    next_pe   = max_id(pert_base) + 1

    ids_desc_existentes = {int(r["id_empresas"]) for r in desc_base}
    ids_fin_existentes  = {int(r["id_empresas"]) for r in fin_base}
    ids_rrhh_existentes = {int(r["id_empresas"]) for r in rrhh_base}
    ids_re_existentes   = {int(r["id_empresas"]) for r in rub_e_base}
    ids_pe_existentes   = {int(r["id_empresas"]) for r in pert_base}

    # ── filas nuevas a agregar ─────────────────────────────────────────────
    new_emp   = list(emp_base)   # copiamos base, agregamos encima
    new_desc  = list(desc_base)
    new_ubic  = list(ubic_base)
    new_rrhh  = list(rrhh_base)
    new_fin   = list(fin_base)
    new_re    = list(rub_e_base)
    new_pe    = list(pert_base)

    stats = {"nuevas": 0, "duplicadas": 0, "con_web": 0, "con_prov": 0, "con_mail": 0}

    for e in empresas:
        nombre = e["nombre"]
        ck = clave_dedupe(nombre)
        ddg = ddg_data.get(nombre, {})

        if ck in claves_existentes:
            stats["duplicadas"] += 1
            eid = claves_existentes[ck]
            # aún así completamos los campos vacíos en las tablas hijas si faltan
        else:
            p_id, _ = guess_pertenencia(nombre)
            eid = next_emp; next_emp += 1
            new_emp.append({
                "id": eid, "nombre": nombre,
                "id_pertenencia_principal": p_id,
                "created_at": TS, "updated_at": TS, "deleted_at": ""
            })
            claves_existentes[ck] = eid
            stats["nuevas"] += 1

        web   = ddg.get("web") or ""
        mail  = ddg.get("email") or ""
        prov  = ddg.get("provincia") or ""
        if web:  stats["con_web"] += 1
        if prov: stats["con_prov"] += 1
        if mail: stats["con_mail"] += 1

        # 09_descripciones
        if eid not in ids_desc_existentes:
            new_desc.append({
                "id": next_desc, "id_empresas": eid,
                "descripcion": e["nota"],
                "pagina_web": web, "imagen_logo": "",
                "historia": "", "created_at": TS, "updated_at": TS
            })
            ids_desc_existentes.add(eid); next_desc += 1

        # 08_ubicaciones (solo si tenemos provincia)
        if prov:
            new_ubic.append({
                "id": next_ubic, "id_empresas": eid,
                "ubicacion": prov, "latitud": "", "longitud": "",
                "created_at": TS, "updated_at": TS
            })
            next_ubic += 1

        # 10_rrhh (placeholder, LinkedIn pendiente de enriquecer)
        if eid not in ids_rrhh_existentes:
            new_rrhh.append({
                "id": next_rrhh, "id_empresas": eid,
                "pagina_linkedin": "", "personas_rrhh": "",
                "created_at": TS, "updated_at": TS,
                "formulario": "", "pagina_careers": ""
            })
            ids_rrhh_existentes.add(eid); next_rrhh += 1

        # 07_datos_financieros
        if eid not in ids_fin_existentes:
            new_fin.append({
                "id": next_fin, "id_empresas": eid,
                "cotizacion_bolsa": 0,
                "resultado_neto_aproximado": "",
                "url_pagina_financiera": web,
                "created_at": TS, "updated_at": TS
            })
            ids_fin_existentes.add(eid); next_fin += 1

        # 06_rubros_empresas
        if eid not in ids_re_existentes:
            rppal, adic = RUBRO_MAP.get(e["categoria"], (11, []))
            new_re.append({
                "id": next_re, "id_empresas": eid,
                "id_rubro_principal": rppal,
                "id_rubros_adicionales": json.dumps(adic),
                "created_at": TS, "updated_at": TS
            })
            ids_re_existentes.add(eid); next_re += 1

        # 04_empresa_pertenencia_especifica
        if eid not in ids_pe_existentes:
            _, esp_id = guess_pertenencia(nombre)
            new_pe.append({
                "id": next_pe, "id_empresas": eid,
                "id_pertenencia_especifica": esp_id,
                "created_at": TS, "updated_at": TS
            })
            ids_pe_existentes.add(eid); next_pe += 1

    # ── guardar ───────────────────────────────────────────────────────────
    def f(n): return os.path.join(SALIDA, n)

    guardar_csv(f("03_empresas.csv"),
        ["id","nombre","id_pertenencia_principal","created_at","updated_at","deleted_at"],
        [[r["id"],r["nombre"],r["id_pertenencia_principal"],r["created_at"],r["updated_at"],r.get("deleted_at","")] for r in new_emp])

    guardar_csv(f("09_descripciones.csv"),
        ["id","id_empresas","descripcion","pagina_web","imagen_logo","historia","created_at","updated_at"],
        [[r["id"],r["id_empresas"],r["descripcion"],r["pagina_web"],r["imagen_logo"],r["historia"],r["created_at"],r["updated_at"]] for r in new_desc])

    guardar_csv(f("08_ubicaciones.csv"),
        ["id","id_empresas","ubicacion","latitud","longitud","created_at","updated_at"],
        [[r["id"],r["id_empresas"],r["ubicacion"],r["latitud"],r["longitud"],r["created_at"],r["updated_at"]] for r in new_ubic])

    guardar_csv(f("10_rrhh.csv"),
        ["id","id_empresas","pagina_linkedin","personas_rrhh","created_at","updated_at","formulario","pagina_careers"],
        [[r["id"], r["id_empresas"],
          r.get("pagina_linkedin",""), r.get("personas_rrhh",""),
          r.get("created_at", TS), r.get("updated_at", TS),
          r.get("Formulario", r.get("formulario","")),
          r.get("Página carrers", r.get("pagina_careers",""))]
         for r in new_rrhh])

    guardar_csv(f("07_datos_financieros_empresas.csv"),
        ["id","id_empresas","cotizacion_bolsa","resultado_neto_aproximado","url_pagina_financiera","created_at","updated_at"],
        [[r["id"],r["id_empresas"],r["cotizacion_bolsa"],r["resultado_neto_aproximado"],r["url_pagina_financiera"],r["created_at"],r["updated_at"]] for r in new_fin])

    guardar_csv(f("06_rubros_empresas.csv"),
        ["id","id_empresas","id_rubro_principal","id_rubros_adicionales","created_at","updated_at"],
        [[r["id"],r["id_empresas"],r["id_rubro_principal"],r["id_rubros_adicionales"],r["created_at"],r["updated_at"]] for r in new_re])

    guardar_csv(f("04_empresa_pertenencia_especifica.csv"),
        ["id","id_empresas","id_pertenencia_especifica","created_at","updated_at"],
        [[r["id"],r["id_empresas"],r["id_pertenencia_especifica"],r["created_at"],r["updated_at"]] for r in new_pe])

    # las 3 tablas de catálogo no cambian: copiar tal cual
    import shutil
    for n in ["01_pertenencia_principales.csv","02_pertenencia_especificas.csv","05_rubros.csv"]:
        shutil.copy(os.path.join(HERE, "fuentes", n), f(n))

    total = len(new_emp)
    print(f"\n[etapa 3] listo")
    print(f"  empresas: base={max_id(emp_base)}  nuevas={stats['nuevas']}  "
          f"duplicadas={stats['duplicadas']}  total={total}")
    print(f"  enriquecidas (de las nuevas): web={stats['con_web']}  "
          f"prov={stats['con_prov']}  mail={stats['con_mail']}")
    print(f"  csvs en: {SALIDA}/")


# ─────────────────────────────────────────────────────────────────────────────
def main():
    ap = argparse.ArgumentParser(
        description="Xlsx parques química -> DDG -> 10 CSV Laravel")
    ap.add_argument("--etapa", type=int, choices=[1, 2, 3],
                    help="1=leer xlsx  2=buscar DDG  3=generar CSV (default: todas)")
    ap.add_argument("--limite", type=int,
                    help="limitar búsquedas DDG a N empresas (debug etapa 2)")
    ap.add_argument("--pausa", type=float, default=2.0,
                    help="segundos entre búsquedas DDG (default: 2)")
    ap.add_argument("--xlsx", default=XLSX,
                    help="ruta al xlsx si está en otro lugar")
    a = ap.parse_args()
    if a.xlsx != XLSX:
        pass  # ruta alternativa se pasa directo a etapa1_leer

    xlsx_path = a.xlsx
    if a.etapa == 1 or a.etapa is None:
        etapa1_leer(xlsx_path)
    if a.etapa == 2 or a.etapa is None:
        etapa2_buscar(limite=a.limite, pausa=a.pausa)
    if a.etapa == 3 or a.etapa is None:
        etapa3_generar()


if __name__ == "__main__":
    main()
