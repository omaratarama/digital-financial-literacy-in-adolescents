#!/usr/bin/env python3
"""Ejecución FORMAL de ERIC por el API oficial (la Vía B del archivo de ecuaciones).
Tres consultas: descriptores (127 registros), amplia (9) y específica como control (1).
La descarga va por lotes de 200 con pausa de 1.5 s para no agobiar el API, y cada JSON guarda
la query, la URL exacta, el numFound y la fecha de ejecución: trazabilidad PRISMA-S pura,
la URL es reproducible tal cual.
"""
import json, urllib.parse, urllib.request, os, sys, time

BASE = "/home/z/my-project/download/PROGRAMA_REVISIONES_SISTEMATICAS/INVESTIGACION_02_ALFABETIZACION_FINANCIERA_DIGITAL/03_BASE_BIBLIOGRAFICA/importaciones/eric"
API = "https://api.ies.ed.gov/eric/"
FIELDS_EXPORT = "title,author,source,publicationdateyear,description,subject,ericid,peer_reviewed"
FIELDS_COUNT = "title,publicationdateyear,peer_reviewed"
FILTROS = "AND peerreviewed:T AND publicationdateyear:[2016 TO 2026]"

A1 = '("digital financial literacy" OR "digital financial education" OR "digital financial capability" OR "digital financial knowledge" OR "fintech literacy")'
A2_FULL = '("financial literacy" OR "financial education" OR "financial capability" OR "financial knowledge" OR "financial competence")'
D = '(digital OR fintech OR "mobile banking" OR "mobile payment" OR "digital payment" OR cryptocurrency OR "e-wallet" OR "electronic wallet")'
B = '(adolescen* OR teen* OR "high school*" OR "secondary school*" OR "secondary education")'

QUERIES = {
    "descriptores": '(subject:"financial literacy" OR subject:"money management" OR subject:"financial education") AND (subject:"adolescents" OR subject:"secondary school students" OR subject:"high school students")' + " " + FILTROS,
    "amplia": f"{A2_FULL} AND {D} AND {B} " + FILTROS,
    "especifica": f"{A1} AND {B} " + FILTROS,
}

def fetch(query, rows, start, fields):
    params = urllib.parse.quote(query, safe="")
    url = f"{API}?search={params}&format=json&rows={rows}&start={start}&fields={urllib.parse.quote(fields, safe=',')}"
    req = urllib.request.Request(url, headers={"User-Agent": "revisao-sistematica-est02/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.loads(r.read().decode("utf-8"))
    resp = data.get("response", data)
    return url, resp

def run(name, formal):
    q = QUERIES[name]
    url, resp = fetch(q, rows=1, start=0, fields=FIELDS_COUNT)
    num = resp.get("numFound")
    print(f"[{name}] numFound={num}")
    out = {"consulta": name, "query": q, "numFound": num,
           "fecha_ejecucion": "2026-12-16", "hora_zona": "America/Lima",
           "via": "API oficial ERIC (Vía B)", "documentos": []}
    if formal:
        start, total = 0, 0
        while start < int(num):
            url2, resp2 = fetch(q, rows=200, start=start, fields=FIELDS_EXPORT)
            docs = resp2.get("docs", [])
            out["documentos"].extend(docs)
            total += len(docs)
            print(f"   lote start={start}: {len(docs)} docs (acumulado {total})")
            if not docs:
                break
            start += 200
            time.sleep(1.5)
        out["url_ejecucion"] = url2
        out["total_recuperados"] = total
    else:
        url2, resp2 = fetch(q, rows=20, start=0, fields=FIELDS_COUNT)
        out["url_ejecucion"] = url2
        out["documentos_muestra"] = resp2.get("docs", [])
    fname = f"F03_import_ERIC_{name}_2026-12-16.json" if formal else f"F03_control_ERIC_{name}_2026-12-16.json"
    path = os.path.join(BASE, fname)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"   guardado: {fname} ({os.path.getsize(path)} bytes)")
    return out

if __name__ == "__main__":
    os.makedirs(BASE, exist_ok=True)
    run("descriptores", formal=True)
    run("amplia", formal=True)
    run("especifica", formal=False)
