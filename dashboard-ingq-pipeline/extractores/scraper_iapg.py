#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scraper_iapg.py — empresas socias del IAPG (Instituto Argentino del Petróleo y del Gas).

El directorio está en una sola página (https://iapg.org.ar/empresas-socias/),
listado como texto plano dentro de widgets Elementor heading separados por <br/>.
No hay fichas individuales ni paginación.

Con --check busca la web oficial de cada empresa vía DuckDuckGo.

  python scraper_iapg.py                  # extrae nombres
  python scraper_iapg.py --check          # + web oficial vía DuckDuckGo
  python scraper_iapg.py --check --out /ruta/iapg_asociados.json
"""
import argparse, json, os, sys, time
import requests
from bs4 import BeautifulSoup

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "enriquecimiento"))

URL  = "https://iapg.org.ar/empresas-socias/"
HEAD = {"User-Agent": "Mozilla/5.0 (compatible; DashboardIngQ/1.0)"}

# Entradas que aparecen en el HTML pero no son empresas
SKIP = {"Sede Central", "Empresas Socias"}


def listar_empresas() -> list[dict]:
    r = requests.get(URL, headers=HEAD, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    empresas = []
    for widget in soup.select('[data-widget_type="heading.default"]'):
        p = widget.select_one(".elementor-heading-title")
        if not p:
            continue
        for fragmento in p.decode_contents().split("<br/>"):
            nombre = BeautifulSoup(fragmento, "html.parser").get_text(strip=True)
            if nombre and 3 <= len(nombre) <= 90 and nombre not in SKIP:
                empresas.append({"nombre": nombre})

    return empresas


def web_oficial_ddg(nombre: str) -> str | None:
    try:
        import ddg_client as ddg
        for r in ddg.buscar(f"{nombre} Argentina sitio oficial", max_results=5):
            href = r.get("href", "")
            if href and not ddg.es_agregador(href) and "iapg.org" not in href:
                return f"https://{ddg.host_de(href)}"
    except Exception:
        pass
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="web oficial vía DuckDuckGo")
    ap.add_argument("--out", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "fuentes", "iapg_asociados.json"))
    ap.add_argument("--pausa", type=float, default=2.0)
    a = ap.parse_args()

    print(f"Descargando {URL} …")
    asociados = listar_empresas()
    print(f"  {len(asociados)} empresas encontradas")

    if a.check:
        for i, item in enumerate(asociados, 1):
            try:
                item["web"] = web_oficial_ddg(item["nombre"])
                print(f"[{i}/{len(asociados)}] {item['nombre'][:50]:<50}  {item.get('web') or '-'}")
            except Exception as e:
                print(f"[{i}] ERROR {item['nombre']}: {e}")
            time.sleep(a.pausa)

    out = a.out
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(
        {"_meta": {"fuente": "IAPG", "url": URL, "total": len(asociados)},
         "asociados": asociados},
        open(out, "w", encoding="utf-8"),
        ensure_ascii=False, indent=2,
    )
    print(f"Guardado -> {out}")


if __name__ == "__main__":
    main()
