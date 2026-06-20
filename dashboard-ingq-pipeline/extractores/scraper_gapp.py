#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scraper_gapp.py — asociados de GAPP (https://gapp-oil.com.ar/empresa-asociadas-gapp/).

GAPP es WordPress; los asociados son el custom post type 'asociado'. Dos caminos
(el script intenta en orden y vos podés forzar uno para debuggear):

  1) REST API  (recomendado): /wp-json/wp/v2/asociado?per_page=100&page=N
     -> acá se "varía el índice de página" (page=1,2,3...) hasta que no haya más.
  2) HTML       (fallback):   /empresa-asociadas-gapp/page/N/  (parseo de tarjetas)

Cada asociado: nombre, url ficha, línea/producto, logo. Con --detalle entra a la
ficha por normas/industrias/web. Con --check cruza la web oficial vía DuckDuckGo.

  python scraper_gapp.py                      # REST, todas las páginas
  python scraper_gapp.py --modo html          # forzar HTML
  python scraper_gapp.py --detalle --check    # + fichas + web oficial DDG
  python scraper_gapp.py --page 2             # SOLO la página 2 (debug)
"""
import argparse, json, os, re, sys, time
import requests
from bs4 import BeautifulSoup

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "enriquecimiento"))

BASE = "https://gapp-oil.com.ar"
LIST_HTML = BASE + "/empresa-asociadas-gapp/"
REST = BASE + "/wp-json/wp/v2/asociado"
HEAD = {"User-Agent": "Mozilla/5.0 (compatible; DashboardIngQ/1.0)"}


def via_rest(page=None, per_page=100, pausa=1.0):
    """Recorre la REST API variando ?page=N. Si page se da, baja sólo esa."""
    out, n = [], page or 1
    while True:
        r = requests.get(REST, params={"per_page": per_page, "page": n}, headers=HEAD, timeout=30)
        if r.status_code == 400:      # WP devuelve 400 cuando te pasaste de página
            break
        r.raise_for_status()
        data = r.json()
        if not data:
            break
        for p in data:
            out.append({
                "nombre": BeautifulSoup(p.get("title", {}).get("rendered", ""), "html.parser").get_text(),
                "url": p.get("link"),
                "slug": p.get("slug"),
            })
        print(f"  REST page={n}: {len(data)} asociados (acumulado {len(out)})")
        if page or len(data) < per_page:
            break
        n += 1; time.sleep(pausa)
    return out


def via_html(page=None, max_pages=20, pausa=1.0):
    """Fallback: parsea las tarjetas del archivo HTML, variando /page/N/."""
    out, n = [], page or 1
    while n <= (page or max_pages):
        url = LIST_HTML if n == 1 else f"{LIST_HTML}page/{n}/"
        r = requests.get(url, headers=HEAD, timeout=30)
        if r.status_code == 404:
            break
        soup = BeautifulSoup(r.text, "html.parser")
        tarjetas = soup.select('a[href*="/empresas-asociadas/"], a[href*="post_type=asociado"]')
        nuevos = 0
        for a in tarjetas:
            nombre = a.get_text(strip=True)
            href = a.get("href")
            if nombre and href and not any(x["url"] == href for x in out):
                out.append({"nombre": nombre, "url": href}); nuevos += 1
        print(f"  HTML page={n}: +{nuevos} (acumulado {len(out)})")
        if page or nuevos == 0:
            break
        n += 1; time.sleep(pausa)
    return out


def ficha(url, pausa=1.0):
    soup = BeautifulSoup(requests.get(url, headers=HEAD, timeout=30).text, "html.parser")
    d = {}
    og = soup.find("meta", property="og:image")
    if og: d["logo"] = og.get("content")
    texto = soup.get_text("\n", strip=True)
    for k, lbl in [("normas", "Normas de gestión"),
                   ("lineas", "Líneas y productos"),
                   ("industrias", "Industrias")]:
        m = re.search(lbl + r"\s*\n(.+?)(?:\n[A-ZÁÉÍÓÚ]|\Z)", texto, re.S)
        if m:
            d[k] = [x.strip() for x in m.group(1).split("\n") if x.strip()][:10]
    for a in soup.select('a[href^="http"]'):
        h = a.get("href", "")
        if "gapp-oil" not in h and not h.startswith(("https://wa.me", "mailto")) \
           and not any(s in h for s in ("facebook", "linkedin", "twitter", "instagram")):
            d.setdefault("web", h); break
    time.sleep(pausa)
    return d


def web_oficial_ddg(nombre):
    try:
        import ddg_client as ddg
        for r in ddg.buscar(f"{nombre} Argentina sitio oficial", max_results=5):
            if not ddg.es_agregador(r.get("href")) and "gapp-oil" not in (r.get("href") or ""):
                return f"https://{ddg.host_de(r['href'])}"
    except Exception:
        pass
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modo", choices=["rest", "html"], default="rest")
    ap.add_argument("--page", type=int, help="bajar SOLO esta página (debug)")
    ap.add_argument("--detalle", action="store_true")
    ap.add_argument("--check", action="store_true", help="web oficial vía DuckDuckGo")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fuentes", "gapp_asociados.json"))
    ap.add_argument("--pausa", type=float, default=1.0)
    a = ap.parse_args()

    try:
        base = via_rest(a.page, pausa=a.pausa) if a.modo == "rest" else via_html(a.page, pausa=a.pausa)
        if not base and a.modo == "rest":
            print("REST vacío -> fallback HTML"); base = via_html(a.page, pausa=a.pausa)
    except Exception as e:
        print("REST falló (%s) -> fallback HTML" % e); base = via_html(a.page, pausa=a.pausa)

    print(f"GAPP: {len(base)} asociados")
    if a.detalle or a.check:
        for i, item in enumerate(base, 1):
            try:
                if a.detalle: item.update(ficha(item["url"], a.pausa))
                if a.check:   item["web_ddg"] = web_oficial_ddg(item["nombre"])
                print(f"[{i}/{len(base)}] {item['nombre'][:45]}")
            except Exception as e:
                print(f"[{i}] ERROR {item['nombre']}: {e}")

    json.dump({"_meta": {"fuente": "GAPP", "url": LIST_HTML, "total": len(base)},
               "asociados": base},
              open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("Guardado ->", a.out)


if __name__ == "__main__":
    main()
