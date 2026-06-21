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
        q = re.sub(r",\s*Argentina\s*$", "", direccion, flags=re.I).strip()
        r = requests.get("https://nominatim.openstreetmap.org/search",
                         params={"q": q + ", Argentina", "format": "json", "limit": 1},
                         headers={"User-Agent": "DashboardIngQ/1.0 (exeqfuen@gmail.com)"}, timeout=20)
        j = r.json(); time.sleep(1.1)        # política Nominatim: máx 1 req/seg
        return (float(j[0]["lat"]), float(j[0]["lon"])) if j else (None, None)
    except Exception:
        return None, None

CIUDADES = (r"Buenos Aires|Neuqu[eé]n|C[oó]rdoba|Mendoza|Rosario|Comodoro|Chubut|Salta|"
            r"Tucum[aá]n|Mar del Plata|Bah[ií]a Blanca|La Plata|Santa Fe|Cipolletti|"
            r"San Mart[ií]n|Villa Mercedes|R[ií]o Gallegos|R[ií]o Negro|Jujuy|"
            r"Entre R[ií]os|Misiones|Formosa|Neuquen")
def direccion_de(nombre, resultados):
    # P1: etiqueta explícita
    rx1 = re.compile(r"(?:Direcci[oó]n|Domicilio|Sede|Ubicaci[oó]n)\s*:\s*([^.\n]{10,120})", re.I)
    # P2: "se encuentra en <dir>"
    rx2 = re.compile(r"se encuentra en\s+([^.\n]{10,120})", re.I)
    # P3: "Avenida|Av.|Calle|..." sin importar lo que sigue
    rx3 = re.compile(r"((Avenida|Av\.?|Bv\.?|Boulevard|Calle|Ruta|Camino|Autopista|Acceso)\s+[^\n]{6,100})", re.I)
    # P4: Calle Número, Ciudad
    rx4 = re.compile(r"([A-ZÁÉÍÓÚÑ][a-zA-ZáéíóúñÁÉÍÓÚÑ '.]+\s+\d{2,5}[\s\S]{0,80}"
                     r"(?:" + CIUDADES + r")[^.\n]{0,40})", re.I)
    for rx in (rx1, rx2, rx3, rx4):
        for r in resultados:
            body = r.get("body", "") or ""
            m = rx.search(body)
            if m: return m.group(1).strip()[:120]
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
