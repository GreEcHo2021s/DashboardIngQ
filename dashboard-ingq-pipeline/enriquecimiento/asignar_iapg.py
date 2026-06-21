#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
asignar_iapg.py — asignación rule-based de rubros y pertenencia para las
empresas IAPG (oil & gas). Complementa a enriquecer_rubros.py y
enriquecer_pertenencia.py cuando duck.ai no responde.

  python asignar_iapg.py --db staging.db [--dry-run]
"""
import argparse, json, re
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import con, DB_DEFAULT, TS

# ── Rubros O&G (ids 21-30 + generales disponibles) ──────────────────────────
# Orden de evaluación: el primero que matchea gana como principal.
# Tupla: (regex_sobre_nombre, id_rubro_principal, [ids_adicionales])
REGLAS_RUBRO = [
    # Transporte de ductos
    (r'oleoducto|gasoducto|oldelval|\btgn\b|tgs.ap|transportadora.*gas|gasoducto.*norte|gasoducto.*sur', 22, [21]),
    # Distribución gas natural
    (r'camuzzi|gasnor|gasnea|gasren|litoral.?gas|naturgy|metrogas|gas.pampeana|mercado.*gas|meg.s\.a|compañia.mega|mega.s\.a', 23, [22]),
    # Refinación / procesamiento
    (r'refiner|refinor|petroquimica|procesam|raizen', 24, [21, 25]),
    # Servicios petroleros
    (r'halliburton|baker.?hughes|schlumberger|weatherford|sertecpet|servicios.*san.antonio|san.antonio.inter|'
     r'pecom.serv|nabors|helmerich|wellbore|welltec|lufkin|tuboscope|superior.energy|dls.archer|'
     r'tacker|capesp|camara.*patagonica|camara.*servicios|proilde|htmsa|htm.s\.a|btusa|btu.s\.a', 25, [27]),
    # Equipos / Tecnología Petrolera
    (r'\babb\b|emerson|honeywell|siemens|schneider.electric|endress|hoerbiger|'
     r'hexagon|delta.compres|enerflex|apex.metalurg|cv.control|control.para.la.industria|'
     r'tecmes|texas.control|john.crane|valvtronic|valvulas.worcester|aro.s\.a|'
     r'meier.*fischer|rosenarg|tubos.argent|tubesteel|petroplastic|'
     r'reinforced.plastic|socotherm|spark.energy|triwatt|turbigas|gpower|'
     r'morken|faisan|moto.mecanica|finning|voith|topsoe|trane|'
     r'noetec|pagustech|secin|tradicom|tcl.s\.a|duralitte|'
     r'cupertino|aggreko|360.s\.a|360.energy', 26, [25, 28]),
    # Ingeniería y Construcción
    (r'techint|sacde|worley|tecnicas.reunidas|isi.mustang|sudbau|dreicon|'
     r'hytech.ingenieria|empresa.neuquina|ensi|meip|ducsol|gie.s\.a|valmec|'
     r'dreicon|wenlen|taval|sertec|delfin.group|'
     r'cetec.sudameric|marlew|brunos|brunos.chilli|bruno.schillig', 27, [25]),
    # Medición e Instrumentación (comparte con Equipos → adic)
    (r'endress.hauser|tecmes|texas.controls|control.para.la.industria|cv.control|'
     r'emerson.*arg|schneider.electric.*arg', 28, [26]),
    # Logística y almacenamiento
    (r'andreani|oiltanking|otamerica|almacen|logist|econat', 29, []),
    # Consultoría
    (r'accenture|kpmg|pistrelli|energy.consulting|ecs.s\.a|consultor|'
     r'cesvi|international.health|pricewaterhouse|deloitte', 30, []),
    # E&P (exploración y producción) — abarca productores y operadores
    (r'ypf|pluspetrol|pan.american.energy|vista.energy|harbour.energy|crown.point|'
     r'phoenix.global|equinor|axion.energy|\broch\b|pampetrol|tecpetrol|geopark|'
     r'new.american.oil|bentia.energy|latitud.45|san.jorge.petroleum|'
     r'petroleos.sudamer|hattrick|cgc|desarrollos.petrol|'
     r'patagonia.resources|vitol|tullow|total.austral|totalenergies|'
     r'chevron|exxon|shell|recursos.y.energia.formosa|refsa|'
     r'gas.y.petroleo.del|pampa.energia|rafael.*albanesi|'
     r'compañia.general.combustibles|compañias.asociadas.petrol|'
     r'colhue.huapi|petroleo', 21, [24, 25]),
]

# Rubro por defecto para IAPG: Servicios Petroleros (el más amplio del sector)
RUBRO_DEFAULT = 25

# ── Pertenencia ──────────────────────────────────────────────────────────────
# Principal: 1=Privada Nacional  2=Multinacional  3=Estatal
# Específica: 1=Subsidiaria multinacional  2=SA nacional  3=Mayoría estatal
#             4=SRL  5=JV capital extranjero  9=Filial grupo latinoamericano

ESTATALES = {
    'pampetrol', 'gas y petroleo del neuquen', 'empresa neuquina de servicios',
    'recursos y energia formosa', 'refsa', 'ypf s.a', 'ypf ',
}

MULTINATIONALES = {
    'abb', 'accenture', 'aggreko', 'baker hughes', 'cameron', 'championx',
    'chevron', 'cupertino', 'emerson', 'endress hauser', 'enerflex',
    'equinor', 'exxonmobil', 'finning', 'halliburton', 'hexagon',
    'hoerbiger', 'honeywell', 'john crane', 'kpmg', 'nabors', 'schneider',
    'schlumberger', 'siemens', 'snf argentina', 'topsoe', 'total austral',
    'trane', 'voith', 'weatherford', 'welltec', 'worley', 'helmerich',
    'lufkin', 'tuboscope', 'superior energy', 'dls archer', 'techint',
    'tecnicas reunidas', 'vitol', 'tullow', 'harbour energy', 'equinor',
    'pan american energy', 'socotherm', 'sertecpet', 'pistrelli',
    'international health services', 'shell argentina', 'compañias asociadas',
    'pampa energia', 'raizen',
}


def clasificar_pertenencia(nombre):
    n = nombre.lower()
    # Estatales
    for patron in ESTATALES:
        if patron in n:
            return 3, 3  # Estatal, empresa mayoría estatal
    # Multinationales conocidas
    for m in MULTINATIONALES:
        if m in n:
            return 2, 1  # Multinacional, subsidiaria
    # S.A.U. → subsidiaria unipersonal de multinacional
    if re.search(r'\bs\.?a\.?u\.?\b', n):
        return 2, 1
    # S.R.L. → suele ser pyme nacional
    if re.search(r'\bs\.?r\.?l\.?\b', n):
        return 1, 4
    # S.A. argentina con "argentina" o ".ar" en clave → nacional
    if 'argentina' in n or re.search(r'\barg\b', n):
        return 1, 2
    # Resto: privada nacional S.A.
    return 1, 2


def asignar_rubro(nombre):
    n = nombre.lower()
    for patron, ppal, adic in REGLAS_RUBRO:
        if re.search(patron, n):
            return ppal, adic
    return RUBRO_DEFAULT, []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--db', default=DB_DEFAULT)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    c = con(a.db)
    # Solo empresas sin rubro (las IAPG, ids ≥ 74)
    pendientes = c.execute(
        'SELECT id, nombre FROM empresas '
        'WHERE NOT EXISTS (SELECT 1 FROM rubros_empresas WHERE id_empresas=empresas.id) '
        'ORDER BY id'
    ).fetchall()
    print(f'Empresas sin rubro: {len(pendientes)}')

    for emp in pendientes:
        eid, nombre = emp['id'], emp['nombre']
        rubro_p, rubro_adic = asignar_rubro(nombre)
        ppal, esp = clasificar_pertenencia(nombre)

        if not a.dry_run:
            # Rubro
            c.execute(
                'INSERT OR IGNORE INTO rubros_empresas '
                '(id_empresas, id_rubro_principal, id_rubros_adicionales, created_at, updated_at) '
                'VALUES (?,?,?,?,?)',
                (eid, rubro_p, json.dumps(rubro_adic), TS, TS)
            )
            # Pertenencia principal
            c.execute(
                'UPDATE empresas SET id_pertenencia_principal=COALESCE(id_pertenencia_principal,?), '
                'updated_at=? WHERE id=?',
                (ppal, TS, eid)
            )
            # Pertenencia específica
            ya = c.execute(
                'SELECT 1 FROM empresa_pertenencia_especifica WHERE id_empresas=? AND id_pertenencia_especifica=?',
                (eid, esp)
            ).fetchone()
            if not ya:
                c.execute(
                    'INSERT INTO empresa_pertenencia_especifica '
                    '(id_empresas,id_pertenencia_especifica,created_at,updated_at) VALUES(?,?,?,?)',
                    (eid, esp, TS, TS)
                )
        print(f'  {nombre[:50]:<50} rubro={rubro_p} ppal={ppal} esp={esp}')

    if not a.dry_run:
        c.commit()
        print(f'Guardado {len(pendientes)} empresas.')
    else:
        print('[dry-run: sin cambios]')

if __name__ == '__main__':
    main()
