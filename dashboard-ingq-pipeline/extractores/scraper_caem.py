#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scraper_caem.py
===============
Scrapea el directorio de asociados de CAEM en profundidad:
  1) recorre las 8 páginas del listado (?_pagination=N) -> nombre + url de ficha
  2) entra a cada ficha y extrae: tipo, minerales, productos, servicios,
     descripción (meta-description) y logo
  3) (opcional --check) cruza con DuckDuckGo para encontrar la web oficial

Salida: caem_asociados.json  (mismo formato que caem_asociados_sample.json,
así build_poc.py lo consume directo).

  pip install requests beautifulsoup4 ddgs
  python scraper_caem.py                 # scrape completo
  python scraper_caem.py --check         # + web oficial vía DuckDuckGo
"""
import argparse, json, os, re, time
import requests
from bs4 import BeautifulSoup

BASE = "https://caem.com.ar"
LISTADO = BASE + "/caem/asociados/"
HEAD = {"User-Agent": "Mozilla/5.0 (compatible; DashboardIngQ/1.0)"}


def get_soup(url, timeout=30):
    r = requests.get(url, headers=HEAD, timeout=timeout)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")


def listar_asociados(max_paginas=8, pausa=1.0):
    """Devuelve [{nombre, url}] de todas las páginas del listado."""
    vistos, out = set(), []
    for n in range(1, max_paginas + 1):
        soup = get_soup(f"{LISTADO}?_pagination={n}")
        for a in soup.select('a[href*="/asociados_caem/"]'):
            href = a.get("href", "")
            nombre = a.get_text(strip=True) or a.get("title", "")
            if href and nombre and href not in vistos:
                vistos.add(href)
                out.append({"nombre": nombre, "url": href})
        time.sleep(pausa)
    return out


def parse_ficha(url, pausa=1.0):
    """Extrae campos estructurados de la ficha de una empresa."""
    soup = get_soup(url)
    d = {"url": url}
    desc = soup.find("meta", attrs={"name": "description"})
    if desc and desc.get("content"):
        d["descripcion"] = desc["content"].strip()
    logo = soup.find("meta", attrs={"property": "og:image"})
    if logo:
        d["logo"] = logo.get("content")

    # bloques "##### Campo  valor": Tipo, Minerales/Productos/Servicios Ofrecidos
    texto = soup.get_text("\n", strip=True)
    def bloque(label):
        m = re.search(label + r"\s*\n(.+?)(?:\n[A-ZÁÉÍÓÚ][^\n]{0,40}\n|\Z)", texto, re.S)
        if not m:
            return []
        items = [x.strip("•- ").strip() for x in m.group(1).split("\n")]
        return [x for x in items if x and len(x) < 80][:8]

    tipo = bloque("Tipo")
    if tipo:
        d["tipo"] = tipo[0]
    for k, lbl in [("minerales", "Minerales Ofrecidos"),
                   ("productos", "Productos ofrecidos"),
                   ("servicios", "Servicios ofrecidos"),
                   ("provincia", "Ubicación de la empresa")]:
        v = bloque(lbl)
        if v:
            d[k] = v if k != "provincia" else v[0]
    time.sleep(pausa)
    return d


def web_oficial_ddg(nombre):
    try:
        from ddgs import DDGS
        with DDGS() as s:
            for r in s.text(f"{nombre} Argentina sitio oficial", region="ar-es", max_results=5):
                host = re.sub(r"^https?://(www\.)?", "", r.get("href", "")).split("/")[0]
                if host and not any(a in host for a in
                        ("linkedin", "facebook", "caem.com", "wikipedia", "instagram")):
                    return f"https://{host}"
    except Exception:
        pass
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="cruzar web oficial con DuckDuckGo")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fuentes", "caem_asociados.json"))
    ap.add_argument("--pausa", type=float, default=1.0)
    a = ap.parse_args()

    print("Listando asociados...")
    base = listar_asociados(pausa=a.pausa)
    print(f"  {len(base)} asociados en el listado")

    asociados = []
    for i, item in enumerate(base, 1):
        try:
            ficha = parse_ficha(item["url"], pausa=a.pausa)
            ficha["nombre"] = item["nombre"]
            if a.check:
                ficha["web"] = web_oficial_ddg(item["nombre"])
            asociados.append(ficha)
            print(f"[{i}/{len(base)}] {item['nombre'][:45]:<45} "
                  f"tipo={ficha.get('tipo','?')}")
        except Exception as e:
            print(f"[{i}/{len(base)}] ERROR {item['nombre']}: {e}")

    json.dump({"_meta": {"fuente": "CAEM", "url": LISTADO, "total": len(asociados)},
               "asociados": asociados},
              open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("Guardado ->", a.out)


if __name__ == "__main__":
    main()
