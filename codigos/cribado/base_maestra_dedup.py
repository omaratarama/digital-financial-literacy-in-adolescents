#!/usr/bin/env python3
"""Fase 3 del estudio 02: arma la base maestra desde las 9 importaciones (Scopus amplia/específica,
WoS amplia/específica, ERIC descriptores/amplia por API y SciELO es/pt/en) y corre la
deduplicación reforzada dentro del mismo pipeline.

Deduplicación por union-find con tres claves: DOI normalizado, título normalizado (sin tildes ni
puntuación) y pid de SciELO (quitando el sufijo de idioma del identificador). Encima va la segunda
pasada (L2): pares con título >=0.95 y mismo año cuyo abstract normalizado coincide >=0.98 se
fusionan — era el caso típico Scopus vs ERIC, donde el abstract solo difiere en entidades HTML,
signos y la línea de copyright. Los pares parecidos que no llegan quedan como "Duplicado dudoso"
para decisión humana (al final salieron 0).

También cuelga en cada registro las banderas de los criterios objetivos (E4 tipo, E5 idioma,
E6 fecha, E10 retractado) y congela los valores de la fase en F03_Valores_fase3.json.
Resultado del estudio: 814 importados -> 493 únicos.
"""
import csv, json, os, re, unicodedata, difflib
from collections import Counter, defaultdict
import xlrd
from openpyxl import load_workbook

R = "/home/z/my-project/download/PROGRAMA_REVISIONES_SISTEMATICAS/INVESTIGACION_02_ALFABETIZACION_FINANCIERA_DIGITAL"
IMP = f"{R}/03_BASE_BIBLIOGRAFICA/importaciones"
OUT_XLSX = f"{R}/03_BASE_BIBLIOGRAFICA/F03_Base_maestra.xlsx"
OUT_JSON = f"{R}/03_BASE_BIBLIOGRAFICA/F03_Valores_fase3.json"
FECHA = "2026-12-16"

# ---------------------------------------------------------------- utilidades
def norm_title(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return re.sub(r"\s+", " ", s)

def norm_doi(s):
    s = str(s or "").strip().lower()
    s = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", s)
    return s.rstrip(" .,").strip()

def norm_year(v):
    if v in (None, ""):
        return None
    m = re.search(r"(19|20)\d{2}", str(v))
    return int(m.group(0)) if m else None

def strip_scielo_id(v):
    s = str(v or "").strip().strip('"').strip()
    return s

def scielo_pid(v):
    s = strip_scielo_id(v)
    return re.sub(r"-[a-z]{2,3}$", "", s)

def as_text(v):
    if isinstance(v, list):
        return "; ".join(str(x) for x in v if str(x).strip())
    return str(v or "").strip()

def lang_codes(raw):
    r = str(raw or "").strip().lower()
    if not r:
        return "sin_dato", False
    tokens = [t.strip() for t in re.split(r"[,;]", r) if t.strip()]
    codes, otro = set(), False
    for t in tokens:
        if any(k in t for k in ["espanhol", "español", "spanish"]):
            codes.add("es")
        elif any(k in t for k in ["inglês", "inglés", "english"]):
            codes.add("en")
        elif any(k in t for k in ["português", "portuguese"]):
            codes.add("pt")
        elif t:
            otro = True
    if not codes and otro:
        return "otro", True
    if otro:
        return "otro_" + "_".join(sorted(codes)), True
    if not codes:
        return "sin_dato", False
    return "_".join(sorted(codes)), False

APTO_TIPOS = {"article", "review", "article; early access"}

# ---------------------------------------------------------------- lectores
def read_scopus(path, variante):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            rows.append(dict(
                fuente="Scopus", variante=variante, archivo=os.path.basename(path),
                titulo=str(x.get("Title") or "").strip(),
                autores=str(x.get("Authors") or "").strip(),
                anio=norm_year(x.get("Year")),
                revista=str(x.get("Source title") or "").strip(),
                doi=norm_doi(x.get("DOI")),
                url=str(x.get("Link") or "").strip(),
                tipo=str(x.get("Document Type") or "").strip(),
                idioma_raw=str(x.get("Language of Original Document") or "").strip(),
                kw=str(x.get("Author Keywords") or "").strip(),
                kw_idx=str(x.get("Index Keywords") or "").strip(),
                abstract=str(x.get("Abstract") or "").strip(),
                id_nativo=f"EID:{str(x.get('EID') or '').strip()}",
                texto_extra=json.dumps({k: str(v) for k, v in x.items()}, ensure_ascii=False),
            ))
    return rows

def read_wos(path, variante):
    rows = []
    book = xlrd.open_workbook(path)
    sh = book.sheet_by_index(0)
    hdr = [str(sh.cell_value(0, c)).strip() for c in range(sh.ncols)]
    for r in range(1, sh.nrows):
        vals = [sh.cell_value(r, c) for c in range(sh.ncols)]
        if not any(str(v).strip() for v in vals):
            continue
        x = dict(zip(hdr, vals))
        kw = str(x.get("Author Keywords") or "").strip()
        kp = str(x.get("Keywords Plus") or "").strip()
        rows.append(dict(
            fuente="Web of Science", variante=variante, archivo=os.path.basename(path),
            titulo=str(x.get("Article Title") or "").strip(),
            autores=str(x.get("Authors") or "").strip(),
            anio=norm_year(x.get("Publication Year")),
            revista=str(x.get("Source Title") or "").strip(),
            doi=norm_doi(x.get("DOI")),
            url="",
            tipo=str(x.get("Document Type") or "").strip(),
            idioma_raw=str(x.get("Language") or "").strip(),
            kw=kw, kw_idx=kp,
            abstract=str(x.get("Abstract") or "").strip(),
            id_nativo=f"UT:{str(x.get('UT (Unique WOS ID)') or '').strip()}",
            texto_extra=json.dumps({k: str(v) for k, v in x.items()}, ensure_ascii=False),
        ))
    return rows

def read_scielo(path, variante):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            journal = str(x.get("Journal") or "").strip()
            source = str(x.get("Source") or "").strip()
            rows.append(dict(
                fuente="SciELO", variante=variante, archivo=os.path.basename(path),
                titulo=str(x.get("Title") or "").strip(),
                autores=str(x.get("Author(s)") or "").strip(),
                anio=norm_year(x.get("Publication year")),
                revista=journal or source,
                doi="",
                url=str(x.get("Fulltext URL") or str(x.get("Fulltext URL ") or "").strip()).strip(),
                tipo="sin_dato",
                idioma_raw=str(x.get("Language(s)") or "").strip(),
                kw="", kw_idx="", abstract="",
                id_nativo=f"SciELO:{strip_scielo_id(x.get('ID'))}",
                texto_extra=json.dumps({k: str(v) for k, v in x.items()}, ensure_ascii=False),
            ))
    return rows

def read_eric(path, variante):
    rows = []
    data = json.load(open(path, encoding="utf-8"))
    for x in data.get("documentos", []):
        rows.append(dict(
            fuente="ERIC", variante=variante, archivo=os.path.basename(path),
            titulo=str(x.get("title") or "").strip(),
            autores=as_text(x.get("author")),
            anio=norm_year(x.get("publicationdateyear")),
            revista=as_text(x.get("source")),
            doi="",
            url=f"https://eric.ed.gov/?id={x.get('ericid', '').strip()}",
            tipo="sin_dato",
            idioma_raw="",
            kw=as_text(x.get("subject")),
            kw_idx="", abstract=as_text(x.get("description")),
            id_nativo=f"ERIC:{str(x.get('ericid') or '').strip()}",
            texto_extra=json.dumps(x, ensure_ascii=False),
        ))
    return rows

# ---------------------------------------------------------------- carga
REC = []
REC += read_scopus(f"{IMP}/scopus/F03_import_Scopus_amplia_2026-12-16.csv", "Amplia")
REC += read_scopus(f"{IMP}/scopus/F03_import_Scopus_especifica_2026-12-16.csv", "Específica")
REC += read_wos(f"{IMP}/wos/F03_import_WOS_amplia_2026-12-16.xls", "Amplia")
REC += read_wos(f"{IMP}/wos/F03_import_WOS_especifico_2026-12-16.xls", "Específica")
REC += read_eric(f"{IMP}/eric/F03_import_ERIC_descriptores_2026-12-16.json", "Descriptores")
REC += read_eric(f"{IMP}/eric/F03_import_ERIC_amplia_2026-12-16.json", "Amplia")
REC += read_scielo(f"{IMP}/scielo/F03_import_SciELO_es_2026-12-16.csv", "Línea1-es")
REC += read_scielo(f"{IMP}/scielo/F03_import_SciELO_pt_2026-12-16.csv", "Línea1-pt")
REC += read_scielo(f"{IMP}/scielo/F03_import_SciELO_en_2026-12-16.csv", "Línea1-en")
print(f"Registros importados: {len(REC)}")

BASE_PRIO = {"Scopus": 1, "Web of Science": 2, "ERIC": 3, "SciELO": 4}
VAR_PRIO = {"Amplia": 1, "Específica": 2, "Descriptores": 3}

# claves de dedup
for i, r in enumerate(REC):
    r["idx"] = i
    r["doi_norm"] = r["doi"]
    r["tit_norm"] = norm_title(r["titulo"])
    r["keys"] = []
    if r["doi_norm"]:
        r["keys"].append("doi:" + r["doi_norm"])
    if r["tit_norm"]:
        r["keys"].append("t:" + r["tit_norm"])
    if r["fuente"] == "SciELO":
        r["keys"].append("sid:" + scielo_pid(r["id_nativo"].split(":", 1)[1]))

parent = list(range(len(REC)))
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[max(ra, rb)] = min(ra, rb)

keymap = defaultdict(list)
for r in REC:
    for k in r["keys"]:
        keymap[k].append(r["idx"])
multi = {k: v for k, v in keymap.items() if len(v) > 1}
for k, idxs in multi.items():
    for i in idxs[1:]:
        union(idxs[0], i)

# ---------------------------------------------------------------- banderas
for r in REC:
    tipo_l = r["tipo"].strip().lower()
    r["flag_tipo"] = "apto_Article_Review" if tipo_l in APTO_TIPOS else (
        "no_apto_" + tipo_l if tipo_l else "no_apto_sin_dato")
    codes, otro = lang_codes(r["idioma_raw"])
    r["idioma_code"] = codes
    r["flag_idioma"] = ("otro_idioma" if otro else ("ok_es_en_pt" if codes != "sin_dato" else "sin_dato"))
    y = r["anio"]
    r["flag_fecha"] = "ok_2016_2026" if (y and 2016 <= y <= 2026) else ("fuera_periodo" if y else "sin_año")
    blob_retract = (r["titulo"] + " " + r["abstract"] + " " + r["tipo"]).lower()
    r["flag_retractado"] = "sí" if "retract" in blob_retract else "no"
    r["flag_sin_abstract"] = "sí" if not r["abstract"] else "no"
    r["flag_sin_doi"] = "sí" if not r["doi_norm"] else "no"
    r["flag_incompleto"] = "sí" if (not r["titulo"] or not y or not r["revista"]) else "no"

# pares candidatos por similitud de título (difflib; mismos clusters ya fusionados se omiten)
candidatos = []
recs_sorted = sorted(REC, key=lambda r: r["idx"])
for a in range(len(recs_sorted)):
    for b in range(a + 1, len(recs_sorted)):
        ra, rb = recs_sorted[a], recs_sorted[b]
        if find(ra["idx"]) == find(rb["idx"]) or not ra["tit_norm"] or not rb["tit_norm"]:
            continue
        ya, yb = ra["anio"], rb["anio"]
        if ya and yb and ya != yb:
            continue
        ratio = difflib.SequenceMatcher(None, ra["tit_norm"], rb["tit_norm"]).ratio()
        if ratio >= 0.95:
            candidatos.append((ra["idx"], rb["idx"], round(ratio, 3)))

# segunda pasada (L2): fusión con abstract casi idéntico — regla compuesta documentada:
# candidatos (título ≥0.95 + mismo año) AND similitud de abstract normalizado ≥0.98.
# Justificación: versiones inter-base del mismo artículo (p. ej. Scopus vs ERIC) cuyo
# abstract difiere solo en entidades HTML, signos y línea de copyright.
fusion_por_abstract = []
for ia, ib, ratio in candidatos:
    ta, tb = REC[ia].get("abstract", ""), REC[ib].get("abstract", "")
    if ta and tb:
        sim = difflib.SequenceMatcher(None, norm_title(ta), norm_title(tb)).ratio()
        if sim >= 0.98:
            union(ia, ib)
            fusion_por_abstract.append((ia, ib, round(sim, 3)))
print(f"Candidatos por título: {len(candidatos)} | fusiones por abstract idéntico: {len(fusion_por_abstract)}")

# ---------------------------------------------------------------- principales y estados
clusters = defaultdict(list)
for r in REC:
    clusters[find(r["idx"])].append(r["idx"])

principal_of = {}
for root, idxs in clusters.items():
    idxs.sort(key=lambda i: (BASE_PRIO[REC[i]["fuente"]], VAR_PRIO.get(REC[i]["variante"], 9), i))
    principal_of[root] = idxs[0]
    for i in idxs:
        REC[i]["cluster_members"] = idxs

for r in REC:
    root = find(r["idx"])
    p = principal_of[root]
    if r["idx"] == p:
        r["estado_dup"] = "Único"
        r["dup_de"] = ""
    else:
        bases = {REC[j]["fuente"] for j in REC[p]["cluster_members"]}
        r["estado_dup"] = "Duplicado exacto"
        r["dup_de"] = f"DF-{p+1:04d} ({'/'.join(sorted(bases))})"

# candidatos no fusionados por abstract -> "Duplicado dudoso" (se revisan a mano)
dudosos = []
for ia, ib, ratio in candidatos:
    if find(ia) == find(ib):
        continue
    menor = max(ia, ib, key=lambda i: (BASE_PRIO[REC[i]["fuente"]], VAR_PRIO.get(REC[i]["variante"], 9), i))
    otro_i = ib if menor == ia else ia
    if REC[menor]["estado_dup"] == "Único":
        REC[menor]["estado_dup"] = "Duplicado dudoso"
        REC[menor]["dup_de"] = f"DF-{otro_i+1:04d} (similitud {ratio})"
    dudosos.append((ia, ib, ratio))

# ---------------------------------------------------------------- IDs y exclusividad
for r in REC:
    r["ID"] = f"DF-{r['idx']+1:04d}"
    members = r.get("cluster_members", [r["idx"]])
    bases = {REC[j]["fuente"] for j in members}
    r["exclusivo"] = "Sí" if len(bases) == 1 else "No"
    r["id_coincidentes"] = "; ".join(REC[j]["id_nativo"] for j in members)
    r["clave_dup"] = next((k for k in r["keys"] if k.startswith("doi:")), "") or \
        next((k for k in r["keys"] if k.startswith("sid:")), "") or \
        next((k for k in r["keys"] if k.startswith("t:")), "")
    if r["estado_dup"] == "Único" and len(members) > 1:
        otros = [(j, REC[j]) for j in members if j != r["idx"]]
        det = "; ".join(f"DF-{j+1:04d} {o['fuente']}/{o['variante']}" for j, o in otros)
        r["notas_dup"] = f"fusionados en este registro: {det}"
    else:
        r["notas_dup"] = ""

# ---------------------------------------------------------------- escritura XLSX
PLANT = f"{R}/03_BASE_BIBLIOGRAFICA/F03_Base_maestra_PLANTILLA.xlsx"
wb = load_workbook(PLANT)
ws = wb["Base_maestra"]
for rng in list(ws.merged_cells.ranges):
    ws.unmerge_cells(str(rng))
ws.cell(row=2, column=2, value="Base maestra de registros — Fase 3 (Estudio 02: alfabetización financiera digital; deduplicación reforzada DOI + título + pid SciELO; banderas E4/E5/E6/E10)")
wi = wb["Importaciones"]
for rng in list(wi.merged_cells.ranges):
    wi.unmerge_cells(str(rng))
wi.cell(row=2, column=2, value="Registro de importaciones a la base maestra — Estudio 02 (Fase 3)")
HEAD_BASE = [ws.cell(row=4, column=c).value for c in range(2, 24)]
EXTRA = ["Variante_busqueda", "Archivo_import", "Flag_tipo_documento(E4)", "Flag_idioma(E5)",
         "Flag_fecha(E6)", "Flag_retractado(E10)", "Flag_sin_abstract", "Flag_sin_doi", "Flag_incompleto"]
for j, h in enumerate(EXTRA):
    ws.cell(row=4, column=24 + j, value=h)

# limpiar filas de ejemplo previas (solo la fila 5 tenía ID de muestra)
for r in range(5, ws.max_row + 1):
    for c in range(2, 33):
        ws.cell(row=r, column=c, value=None)

for i, r in enumerate(REC):
    row = 5 + i
    kw = r["kw"] + ((" | IK: " + r["kw_idx"]) if r["kw_idx"] else "")
    notas = []
    if r["notas_dup"]:
        notas.append(r["notas_dup"])
    if r["estado_dup"] == "Duplicado exacto":
        notas.append(f"duplicado de {r['dup_de']}")
    elif r["estado_dup"] == "Duplicado dudoso":
        notas.append(f"posible duplicado de {r['dup_de']} — revisar en Fase 4")
    if r["fuente"] == "SciELO":
        notas.append("exportación SciELO sin abstract; texto completo en URL")
    if r["estado_dup"] != "Duplicado exacto" and r["flag_retractado"] == "sí":
        notas.append("revisar retractación")
    vals = [r["ID"], r["titulo"], r["autores"], r["anio"], r["revista"], r["doi_norm"], r["url"],
            r["fuente"], r["tipo"] if r["tipo"] != "sin_dato" else "", r["idioma_code"], kw,
            r["abstract"], r["tit_norm"], r["doi_norm"], r["clave_dup"], r["estado_dup"],
            r["id_coincidentes"], r["exclusivo"], "Pendiente de cribar", "", "Pendiente",
            " | ".join(notas),
            r["variante"], r["archivo"], r["flag_tipo"], r["flag_idioma"], r["flag_fecha"],
            r["flag_retractado"], r["flag_sin_abstract"], r["flag_sin_doi"], r["flag_incompleto"]]
    for c, v in enumerate(vals, start=2):
        ws.cell(row=row, column=c, value=v)

wi = wb["Importaciones"]
imp_rows = [
    ("IMP-01", "F03_import_Scopus_amplia_2026-12-16.csv", "Scopus", "CSV", FECHA + " ~15:57 Lima", 88),
    ("IMP-02", "F03_import_Scopus_especifica_2026-12-16.csv", "Scopus", "CSV", FECHA + " ~15:58 Lima", 3),
    ("IMP-03", "F03_import_WOS_amplia_2026-12-16.xls", "Web of Science", "XLS", FECHA + " ~16:01 Lima", 43),
    ("IMP-04", "F03_import_WOS_especifico_2026-12-16.xls", "Web of Science", "XLS", FECHA + " ~16:04 Lima", 3),
    ("IMP-05", "F03_import_ERIC_descriptores_2026-12-16.json", "ERIC", "JSON (API)", FECHA, 127),
    ("IMP-06", "F03_import_ERIC_amplia_2026-12-16.json", "ERIC", "JSON (API)", FECHA, 9),
    ("IMP-07", "F03_import_SciELO_es_2026-12-16.csv", "SciELO", "CSV", FECHA + " ~16:09 Lima", 172),
    ("IMP-08", "F03_import_SciELO_pt_2026-12-16.csv", "SciELO", "CSV", FECHA + " ~16:09 Lima", 100),
    ("IMP-09", "F03_import_SciELO_en_2026-12-16.csv", "SciELO", "CSV", FECHA + " ~16:10 Lima", 269),
]
notes_imp = {
    "IMP-01": "Exportación SIN filtros de panel (incluye conference/chapters/erratum/otras lenguas) — banderas E4/E5/E6 en la maestra",
    "IMP-02": "Sin filtros de panel",
    "IMP-03": "Sin filtro de idioma en exportación (1 registro en ruso); sin Timespan (1 registro 2012) — banderas E5/E6",
    "IMP-04": "Sin filtros en exportación",
    "IMP-05": "Ejecutada vía API oficial (URL reproducible en el JSON); filtros peerreviewed:T + 2016-2026 en la URL",
    "IMP-06": "Ejecutada vía API oficial; A2 completo (5 términos)",
    "IMP-07": "Solo LÍNEA 1 (tema) según el protocolo; sin filtro de año (5 registros pre-2016) — desviación documentada",
    "IMP-08": "Solo LÍNEA 1; sin filtro de año (7 pre-2016)",
    "IMP-09": "Solo LÍNEA 1; sin filtro de año (21 pre-2016)",
}
for r0 in range(5, ws.max_row + 1):
    for c in range(2, 12):
        wi.cell(row=r0, column=c, value=None)
for i, (imp_id, arch, base, fmt, fecha, n) in enumerate(imp_rows):
    row = 5 + i
    sin_doi = sum(1 for r in REC if r["archivo"] == arch and r["flag_sin_doi"] == "sí")
    sin_abs = sum(1 for r in REC if r["archivo"] == arch and r["flag_sin_abstract"] == "sí")
    vals = [imp_id, arch, base, fmt, fecha, n, sin_doi, sin_abs, "Importado y procesado", notes_imp[imp_id]]
    for c, v in enumerate(vals, start=2):
        wi.cell(row=row, column=c, value=v)

wb.save(OUT_XLSX)
print(f"Guardado {OUT_XLSX}")

# ---------------------------------------------------------------- valores congelados (L3)
def cnt(f):
    return Counter(getattr(r, f) if False else r[f] for r in REC)
valores = {
    "estudio": "02_alfabetizacion_financiera_digital", "fecha_fase3": FECHA,
    "identificacion": {
        "scopus_amplia": 88, "scopus_especifica": 3, "wos_amplia": 43, "wos_especifica": 3,
        "eric_descriptores": 127, "eric_amplia": 9, "eric_especifica_control": 1,
        "scielo_es": 172, "scielo_pt": 100, "scielo_en": 269,
        "total_importado": len(REC)},
    "dedup": {
        "registros_unicos": sum(1 for r in REC if r["estado_dup"] == "Único"),
        "duplicados_exactos": sum(1 for r in REC if r["estado_dup"] == "Duplicado exacto"),
        "duplicados_dudosos": sum(1 for r in REC if r["estado_dup"] == "Duplicado dudoso"),
        "pares_dudosos": [[f"DF-{a+1:04d}", f"DF-{b+1:04d}", ratio] for a, b, ratio in dudosos],
        "fusiones_por_abstract": [[f"DF-{a+1:04d}", f"DF-{b+1:04d}", sim] for a, b, sim in fusion_por_abstract],
        "claves_multi": {k: v for k, v in sorted(multi.items()) if len(v) > 1}},
    "banderas": {k: dict(cnt("flag_" + k)) for k in
                 ["tipo", "idioma", "fecha", "retractado", "sin_abstract", "sin_doi", "incompleto"]},
    "por_base_registros": dict(Counter(r["fuente"] for r in REC)),
}
json.dump(valores, open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"Guardado {OUT_JSON}")

print("\n=== RESUMEN FASE 3 ===")
print("Por base:", valores["por_base_registros"])
print("Dedup:", {k: v for k, v in valores["dedup"].items() if not k.startswith(("claves", "pares"))})
print("Pares dudosos:", valores["dedup"]["pares_dudosos"])
print("Flag tipo:", valores["banderas"]["tipo"])
print("Flag idioma:", valores["banderas"]["idioma"])
print("Flag fecha:", valores["banderas"]["fecha"])
print("Flag retractado:", valores["banderas"]["retractado"])
print("Sin abstract:", valores["banderas"]["sin_abstract"], "| Sin DOI:", valores["banderas"]["sin_doi"], "| Incompleto:", valores["banderas"]["incompleto"])
