#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ddg_client.py — cliente DuckDuckGo compartido por todos los enriquecedores.

- buscar(query)        : resultados de texto (ddgs). Con cache en disco.
- ai_json(prompt)      : LLM gratis de duck.ai. Endpoint NO oficial -> puede
                         fallar; los enriquecedores SIEMPRE tienen fallback sin AI.

El cache (.cache/ddg_cache.json) evita repetir búsquedas al re-correr una etapa
que falló a mitad. Borralo para forzar refresco.
"""
import json, os, re, time, hashlib

CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".cache")
CACHE = os.path.join(CACHE_DIR, "ddg_cache.json")
PAUSA = float(os.environ.get("DDG_PAUSA", "2.0"))

_cache = None
def _load():
    global _cache
    if _cache is None:
        os.makedirs(CACHE_DIR, exist_ok=True)
        _cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    return _cache
def _save():
    json.dump(_cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
def _key(*p): return hashlib.md5("|".join(map(str, p)).encode()).hexdigest()


def buscar(query, max_results=8, region="ar-es", usar_cache=True):
    c = _load(); k = _key("search", query, max_results, region)
    if usar_cache and k in c:
        return c[k]
    from ddgs import DDGS
    with DDGS() as d:
        res = list(d.text(query, region=region, max_results=max_results))
    c[k] = res; _save(); time.sleep(PAUSA)
    return res


def ai_json(prompt, modelo="gpt-4o-mini", timeout=30, usar_cache=True):
    """Pide al LLM gratis de duck.ai un JSON. Devuelve dict o None si falla."""
    c = _load(); k = _key("ai", modelo, prompt)
    if usar_cache and k in c and c[k] is not None:
        return c[k]
    out = _ai_call(prompt, modelo, timeout)
    if out is not None:          # no cachear fallos para poder reintentar
        c[k] = out; _save()
    return out

def _ai_call(prompt, modelo, timeout):
    import requests
    try:
        s = requests.Session()
        s.headers.update({"User-Agent": "Mozilla/5.0"})
        st = s.get("https://duckduckgo.com/duckchat/v1/status",
                   headers={"x-vqd-accept": "1"}, timeout=timeout)
        vqd = st.headers.get("x-vqd-hash-1") or st.headers.get("x-vqd-4")
        if not vqd:
            return None
        r = s.post("https://duckduckgo.com/duckchat/v1/chat",
                   headers={"x-vqd-hash-1": vqd, "Content-Type": "application/json"},
                   json={"model": modelo, "messages": [{"role": "user", "content": prompt}]},
                   timeout=timeout)
        txt = ""
        for line in r.text.splitlines():
            if line.startswith("data:") and "message" in line:
                try: txt += json.loads(line[5:].strip()).get("message", "")
                except Exception: pass
        m = re.search(r"\{.*\}", txt, re.S)
        return json.loads(m.group(0)) if m else None
    except Exception:
        return None


# utilidades comunes a varios enriquecedores
AGREGADORES = ("volza.com", "dnb.com", "rocketreach.co", "facebook.com",
               "instagram.com", "wikipedia.org", "guiaempresas", "cylex",
               "opencorporates", "zoominfo", "apollo.io", "europages",
               "mercadolibre", "twitter.com", "x.com", "youtube.com",
               # directorios / agregadores argentinos
               "linkedin.com", "cuitonline.com", "firmania.com.ar", "dateas.com",
               "bnamericas.com", "todosnegocios.com", "infobel.com", "indicadores.ar",
               "exportargentina.org", "tradeatlas.com", "efindle.com",
               "lapoliticaonline.com", "runrunenergetico.com", "guiasenior.com",
               "52wmb.com", "w20argentina.com", "patagonianexo.com.ar",
               # sitios gubernamentales (no son web de empresa)
               "boletinoficial.gob.ar", "argentina.gob.ar", "gob.ar",
               "abogados.com.ar")
RX_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")

def host_de(url):
    return re.sub(r"^https?://(www\.)?", "", url or "").split("/")[0].lower()

def es_agregador(url):
    h = host_de(url)
    return any(a in h for a in AGREGADORES)
