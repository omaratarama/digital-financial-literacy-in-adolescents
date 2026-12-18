#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Piloto de viabilidad del estudio 02, antes de congelar el protocolo: conteos REALES en
OpenAlex y ERIC para ver si el volumen es manejable y si el término "digital financial literacy"
tiene cuerpo propio en la ventana 2016-2026 (spoiler: no lo tiene — el piloto llevó a la v0.2
de las ecuaciones, con EF general + contexto digital en la amplia).

Los conteos del piloto son de viabilidad: no se citan como resultados y no sustituyen la
ejecución formal (misma regla que en el estudio 01). La evolución anual del término central
queda en piloto/openalex_tendencias_dfl.json.
Nota técnica: OpenAlex a veces devuelve HTTP 429; el GET reintenta con espera exponencial
respetando el Retry-After del servidor.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

# ----------------------------------------------------------------------------
# Configuración
# ----------------------------------------------------------------------------
PROG = "/home/z/my-project/download/PROGRAMA_REVISIONES_SISTEMATICAS"
BASE02 = os.path.join(PROG, "INVESTIGACION_02_ALFABETIZACION_FINANCIERA_DIGITAL")
PIL = os.path.join(BASE02, "02_BUSQUEDAS", "piloto")
os.makedirs(PIL, exist_ok=True)

LIMA = timezone(timedelta(hours=-5))
AHORA = datetime.now(LIMA)
STAMP = AHORA.strftime("%Y-%m-%d %H:%M (hora Lima)")

VENTANA = "from_publication_date:2016-01-01,to_publication_date:2026-12-31"

UA = {"User-Agent": "programa-revisiones-sistematicas/1.0 (piloto estudio 02)"}


def get_json(url, timeout=30, max_attempts=4):
    """GET con reintentos exponenciales (respeta Retry-After). Devuelve dict o {'error': ...}."""
    last_err = None
    waits = [10, 20, 40, 60]
    for i in range(max_attempts):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code}"
            ra = e.headers.get("Retry-After") if e.headers is not None else None
            wait = int(ra) if (ra and str(ra).isdigit()) else waits[min(i, len(waits) - 1)]
            print(f"    (intento {i + 1}: {last_err}; esperando {wait}s)")
            if i == max_attempts - 1:
                break
            time.sleep(min(wait, 90))
        except Exception as e:  # noqa: BLE001
            last_err = str(e)
            print(f"    (intento {i + 1}: {last_err})")
            if i == max_attempts - 1:
                break
            time.sleep(waits[min(i, len(waits) - 1)])
    return {"error": last_err, "url": url}


def oa_search(query, ventana=True):
    """Conteo OpenAlex por título+abstract. Devuelve (count, url, error)."""
    filt = "title_and_abstract.search:" + query
    if ventana:
        filt += "," + VENTANA
    url = "https://api.openalex.org/works?filter=" + urllib.parse.quote(filt, safe="") + "&per-page=0"
    data = get_json(url)
    if "error" in data:
        return None, url, data["error"]
    return data.get("meta", {}).get("count"), url, None


def oa_trend(query, ventana=False):
    """group_by publication_year para la evolución anual."""
    filt = "title_and_abstract.search:" + query
    if ventana:
        filt += "," + VENTANA
    url = "https://api.openalex.org/works?filter=" + urllib.parse.quote(filt, safe="") + "&group_by=publication_year&per-page=0"
    data = get_json(url)
    if "error" in data:
        return None, url, data["error"]
    out = {}
    for g in data.get("group_by", []):
        try:
            out[g["key"]] = int(g["count"])
        except Exception:  # noqa: BLE001
            pass
    return out, url, None


def eric_search(query, con_filtros=True, rows=1):
    """Conteo ERIC vía API oficial. Devuelve (numFound, url, error, titulos_muestra)."""
    q = query
    if con_filtros:
        q += " AND peerreviewed:T AND publicationdateyear:[2016 TO 2026]"
    url = (
        "https://api.ies.ed.gov/eric/?search=" + urllib.parse.quote(q, safe="")
        + f"&format=json&rows={rows}&fields=title,publicationdateyear,peer_reviewed"
    )
    data = get_json(url)
    if "error" in data:
        return None, url, data["error"], []
    n = None
    docs = []
    if isinstance(data, dict):
        resp = data.get("response") or {}
        n = resp.get("numFound")
        if n is None:
            n = (data.get("header") or {}).get("numFound")
        for d in (resp.get("docs") or []):
            docs.append(d.get("title"))
    if n is None:
        return None, url, "Respuesta sin numFound: " + json.dumps(data)[:300], docs
    return n, url, None, docs


# ----------------------------------------------------------------------------
# Consultas — OpenAlex
# ----------------------------------------------------------------------------
OA = [
    ("OA-01", "Término central (EN)", '"digital financial literacy"'),
    ("OA-02", "Central + población (EN)", '"digital financial literacy" AND (adolescent OR adolescents OR teenager OR teenagers OR youth OR "secondary school" OR "high school")'),
    ("OA-03", "Amplia EN: EF genérica + contexto digital + población", '(("financial literacy" OR "financial education" OR "financial capability") AND (digital OR fintech OR "mobile banking" OR "mobile payment" OR "digital payment" OR "digital wallet" OR "e-wallet" OR "electronic wallet" OR cryptocurrency OR cryptocurrencies) AND (adolescent OR adolescents OR teenager OR teenagers OR youth OR "secondary school" OR "high school"))'),
    ("OA-04", "Término central (ES)", '("alfabetización financiera digital" OR "educación financiera digital")'),
    ("OA-05", "Amplia ES: EF + digital + población", '(("educación financiera" OR "alfabetización financiera") AND (digital OR fintech OR "banca móvil" OR "pagos digitales" OR criptomonedas OR "aplicación móvil") AND (adolescentes OR jóvenes OR secundaria OR "educación media"))'),
    ("OA-06", "Término central (PT)", '("alfabetização financeira digital" OR "educação financeira digital")'),
    ("OA-07", "Amplia PT: EF + digital + población", '(("educação financeira" OR "alfabetização financeira") AND (digital OR fintech OR "pagamentos digitais" OR criptomoedas OR "banco digital" OR aplicativo) AND ("ensino médio" OR adolescentes OR jovens))'),
]

# ----------------------------------------------------------------------------
# Consultas — ERIC
# ----------------------------------------------------------------------------
ER = [
    ("ER-01", "Específica EN: término central + población (con filtros)", '("digital financial literacy" OR "digital financial education" OR "digital financial capability" OR "digital financial knowledge" OR "fintech literacy") AND (adolescen* OR teen* OR "high school*" OR "secondary school*" OR "secondary education")', True),
    ("ER-02", "Específica EN sin filtros (crudo)", '("digital financial literacy" OR "digital financial education" OR "digital financial capability" OR "digital financial knowledge" OR "fintech literacy") AND (adolescen* OR teen* OR "high school*" OR "secondary school*" OR "secondary education")', False),
    ("ER-03", "Amplia EN: EF genérica + digital + población (con filtros)", '("financial literacy" OR "financial education" OR "financial capability") AND (digital OR fintech OR "mobile banking" OR "mobile payment" OR "digital payment" OR cryptocurrency OR "e-wallet" OR "electronic wallet") AND (adolescen* OR teen* OR "high school*" OR "secondary school*" OR "secondary education")', True),
    ("ER-04", "Amplia EN sin filtros (crudo)", '("financial literacy" OR "financial education" OR "financial capability") AND (digital OR fintech OR "mobile banking" OR "mobile payment" OR "digital payment" OR cryptocurrency OR "e-wallet" OR "electronic wallet") AND (adolescen* OR teen* OR "high school*" OR "secondary school*" OR "secondary education")', False),
    ("ER-05", "Descriptores ERIC (con filtros)", '(subject:"financial literacy" OR subject:"money management" OR subject:"financial education") AND (subject:"adolescents" OR subject:"secondary school students" OR subject:"high school students")', True),
]

# ----------------------------------------------------------------------------
# Ejecución
# ----------------------------------------------------------------------------
res_oa = {}
print("=" * 78)
print("PILOTO DE VIABILIDAD — ESTUDIO 02 —", STAMP)
print("=" * 78)

for code, label, q in OA:
    if "--eric" in sys.argv:
        break
    n, url, err = oa_search(q)
    res_oa[code] = {"label": label, "query": q, "url": url,
                    "count": n, "error": err}
    print(f"[OpenAlex] {code} {label}: {n if n is not None else 'ERROR: ' + str(err)}")
    time.sleep(2.5)

# Tendencias: término central sin ventana (para ver origen del término) y
# central+población con ventana (candidatos por año dentro de la revisión).
trend_1, url_t1, err_t1 = (None, None, None)
trend_2, url_t2, err_t2 = (None, None, None)
if "--eric" not in sys.argv:
    trend_1, url_t1, err_t1 = oa_trend('"digital financial literacy"', ventana=False)
    time.sleep(1.2)
    trend_2, url_t2, err_t2 = oa_trend('"digital financial literacy" AND (adolescent OR adolescents OR teenager OR teenagers OR youth OR "secondary school" OR "high school")', ventana=True)

tend = {
    "generado": STAMP,
    "termino_central_sin_ventana": {"url": url_t1, "error": err_t1, "por_anio": trend_1 or {}},
    "central_mas_poblacion_2016_2026": {"url": url_t2, "error": err_t2, "por_anio": trend_2 or {}},
}

solo_oa = "--oa" in sys.argv
res_eric = {}
if not solo_oa:
    # ER-00 verificación de parseo: replica una consulta verificada del Estudio 01
    # (E2 amplia sin filtros; esperado ≈331 registros).
    n0, url0, err0, _ = eric_search(
        '"financial literacy" AND (adolescen* OR teen* OR "high school*" OR "secondary school*" OR "secondary education")',
        con_filtros=False)
    print(f"[ERIC]     ER-00 VERIFICACION parseo (esperado ~331): {n0 if n0 is not None else 'ERROR: ' + str(err0)}")
    time.sleep(1.0)
    for code, label, q, filtros in ER:
        rows = 20 if code in ("ER-01", "ER-02", "ER-03", "ER-04") else 1
        n, url, err, docs = eric_search(q, con_filtros=filtros, rows=rows)
        res_eric[code] = {"label": label, "query": q, "url": url,
                          "con_filtros": filtros, "numFound": n, "error": err,
                          "titulos_muestra": docs}
        print(f"[ERIC]     {code} {label}: {n if n is not None else 'ERROR: ' + str(err)}")
        time.sleep(1.0)

# ----------------------------------------------------------------------------
# Guardar evidencia cruda
# ----------------------------------------------------------------------------
if solo_oa:
    eric_path = os.path.join(PIL, "eric_piloto.json")
    if os.path.exists(eric_path):
        with open(eric_path, encoding="utf-8") as f:
            res_eric = json.load(f).get("eric", {})

meta = {
    "estudio": "02 — Alfabetización financiera digital en adolescentes",
    "generado": STAMP,
    "advertencia": "Conteos de VIABILIDAD (piloto). No sustituyen la ejecución formal "
                   "en Scopus/WoS/SciELO ni se citan como resultados del protocolo.",
    "openalex": res_oa,
    "eric": res_eric,
}
with open(os.path.join(PIL, "openalex_piloto.json"), "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
with open(os.path.join(PIL, "openalex_tendencias_dfl.json"), "w", encoding="utf-8") as f:
    json.dump(tend, f, ensure_ascii=False, indent=2)
if not solo_oa:
    with open(os.path.join(PIL, "eric_piloto.json"), "w", encoding="utf-8") as f:
        json.dump({"generado": STAMP, "verificacion_parseo": {"ER-00": n0 if not solo_oa else None},
                   "eric": res_eric}, f, ensure_ascii=False, indent=2)
print("\nEvidencia guardada en:", PIL)

# ----------------------------------------------------------------------------
# Resumen compacto para F01_Delimitacion
# ----------------------------------------------------------------------------
print("\n" + "=" * 78)
print("RESUMEN (pegable en F01_Delimitacion.md)")
print("=" * 78)
for code, r in res_oa.items():
    print(f"  {code}: {r['count']}")
for code, r in res_eric.items():
    print(f"  {code}: {r.get('numFound')}")
    for t in (r.get("titulos_muestra") or [])[:3]:
        if t:
            print(f"      - {t}")
if trend_1:
    anios = {k: v for k, v in sorted(trend_1.items()) if 2016 <= int(k) <= 2026}
    print("\nTendencia 'digital financial literacy' (sin ventana), años 2016-2026:")
    print("  " + json.dumps(anios, ensure_ascii=False))
if trend_2:
    anios2 = {k: v for k, v in sorted(trend_2.items()) if 2016 <= int(k) <= 2026}
    print("Tendencia central+población (2016-2026):")
    print("  " + json.dumps(anios2, ensure_ascii=False))
