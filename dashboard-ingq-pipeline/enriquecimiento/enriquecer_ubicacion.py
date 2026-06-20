#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""enriquecer_ubicacion.py — dirección (DDG) + lat/long (geocoder).

OJO: DuckDuckGo NO geocodifica. Por defecto uso Nominatim (OpenStreetMap, gratis,
1 req/seg, requiere User-Agent). Si preferís Google Maps Geocoding, cambiá geocode().
Esta es una de las 2 etapas que dependen de tu confirmación.
"""
import argparse, time, re
import ddg_client as ddg
from base import con, ancla, faltantes, DB_DEFAULT, TS

def geocode_nominatim(direccion):
    import requests
    try:
        r = requests.get("https://nominatim.openstreetmap.org/search",
                         params={"q": direccion + ", Argentina", "format": "json", "limit": 1},
                         headers={"User-Agent": "DashboardIngQ/1.0 (contacto@tu-mail)"}, timeout=20)
        j = r.json(); time.sleep(1.1)        # política Nominatim: máx 1 req/seg
        return (float(j[0]["lat"]), float(j[0]["lon"])) if j else (None, None)
    except Exception:
        return None, None

def direccion_de(nombre, resultados):
    rx = re.compile(r"((Av\.?|Calle|Ruta|Camino)\s+[^.,\n]{4,60})", re.I)
    for r in resultados:
        m = rx.search(r.get("body", "") or "")
        if m: return m.group(1).strip()
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_DEFAULT); ap.add_argument("--limit", type=int)
    ap.add_argument("--ai", action="store_true"); a = ap.parse_args()
    c = con(a.db)
    ids = faltantes(c, "ubicaciones", "ubicacion")[: a.limit or None]
    print(f"ubicacion: {len(ids)} empresas sin ubicación")
    for i, eid in enumerate(ids, 1):
        nombre, web = ancla(c, eid)
        res = ddg.buscar(f"{nombre} Argentina dirección domicilio contacto")
        dire = direccion_de(nombre, res)
        if not dire and a.ai:
            j = ddg.ai_json(f'Dirección/domicilio de "{nombre}" en Argentina. '
                            f'JSON {{"direccion": "..."}} o null.') or {}
            dire = j.get("direccion")
        lat = lon = None
        if dire: lat, lon = geocode_nominatim(dire)
        if dire:
            c.execute("""INSERT INTO ubicaciones(id_empresas,ubicacion,latitud,longitud,
                         created_at,updated_at) VALUES(?,?,?,?,?,?)""",
                      (eid, dire, lat, lon, TS, TS)); c.commit()
        print(f"[{i}/{len(ids)}] {nombre[:34]:<34} -> {dire or 'sin dir'} "
              f"({lat},{lon})")
    print("ubicacion: listo")

if __name__ == "__main__": main()
