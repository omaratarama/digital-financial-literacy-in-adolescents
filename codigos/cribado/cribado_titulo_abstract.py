#!/usr/bin/env python3
"""Cribado título/abstract de los 493 únicos (ámbito GLOBAL), formalizado directamente en la
base maestra. Cada exclusión lleva UN motivo, el primero que aplica en orden secuencial:
E10 retractado > E4 tipo de documento > E6 fecha > E5 idioma > E1 tema > E2 población.

Las decisiones por registro vienen de est02_decisiones_cribado.json: bandera de tema (DFL
explícito, o EF/AF con contexto digital), población con riesgo invertido (primero se marca la
duda y luego se excluye solo con evidencia) y revisión manual de los 210 registros ambiguos.
Regla conservadora: la duda AVANZA a texto completo; por eso quedan 17 pendientes con su
condición escrita en la nota.
Resultado: 445 excluidos y 48 avanzan (30 potenciales + 17 pendientes + 1 antecedente DF-0051).
"""
import json, re
from collections import Counter
import openpyxl

R = "/home/z/my-project/download/PROGRAMA_REVISIONES_SISTEMATICAS/INVESTIGACION_02_ALFABETIZACION_FINANCIERA_DIGITAL"
GE = json.load(open(f"{R}/03_BASE_BIBLIOGRAFICA/F03_geografia.json", encoding="utf-8"))["registros"]
D = json.load(open("/home/z/my-project/scripts/est02_decisiones_cribado.json", encoding="utf-8"))
DEC = D["decisiones"]; TEMAF = D["tema_flag"]

# --- Estados finales para los registros que avanzan (regla conservadora)
PENDIENTES = {  # población/tema solo resoluble en texto completo (condición)
    "DF-0005": "población «young people» sin rango de edad explícito; verificar segmento adolescente en texto completo",
    "DF-0008": "población «Generation Z» sin rango; verificar proporción adolescente escolar en texto completo",
    "DF-0012": "población del caso (usuarios de la app) no especificada; verificar edad en texto completo",
    "DF-0017": "estudio de instrumentos de enseñanza; verificar población escolar/adolescente en texto completo",
    "DF-0027": "«Turkish Youth» sin rango de edad; verificar nivel educativo en texto completo",
    "DF-0043": "«Generation Z» sin rango; verificar proporción adolescente escolar en texto completo",
    "DF-0044": "población de jugadores del escape game no especificada; verificar uso escolar en texto completo",
    "DF-0067": "curso online de EF (K-12 y educación superior como contexto); verificar edad real de los usuarios",
    "DF-0069": "muestra del experimento VR no descrita en el abstract; verificar edad/nivel en texto completo",
    "DF-0072": "entrenamiento docente; verificar que los desenlaces medidos sean de estudiantes escolares",
    "DF-0079": "nivel escolar de los estudiantes no especificado en el abstract; verificar en texto completo",
    "DF-0096": "alumnas del programa Invest in Girls (secundaria) evaluadas como alumnas; verificar segmento",
    "DF-0179": "juegos en educación económica; verificar nivel escolar de la muestra en texto completo",
    "DF-0240": "«younger population»/estudiantes; verificar nivel educativo en texto completo",
    "DF-0399": "inclusión curricular de EF con bitcoin; verificar nivel educativo objetivo en texto completo",
    "DF-0107": "alumnado con discapacidad auditiva y competencias cívicas con énfasis en FL; verificar componente digital y pertinencia en texto completo",
    "DF-0183": "«big game» para EF en adolescentes; verificar si el juego tiene componente digital; país no identificable en metadatos",
}
ANTECEDENTES = {"DF-0051": "revisión narrativa de programas de EF en niños y adolescentes con herramientas digitales (D06: antecedente, no estudio primario)"}

E_MAP = {"M1": "E1_Fuera_de_tema", "M2": "E2_Población_no_secundaria", "M3": "E4_Tipo_documento_no_apto",
         "M4": "E6_Fecha_fuera_periodo", "M5": "E5_Idioma_no_incluido"}

# ----------------------------------------------------------------- 1. maestra
p = f"{R}/03_BASE_BIBLIOGRAFICA/F03_Base_maestra.xlsx"
wb = openpyxl.load_workbook(p)
ws = wb["Base_maestra"]
rows = list(ws.iter_rows(values_only=False))
hdr_i = next(i for i, r in enumerate(rows) if r[1].value == "ID")
hdr = {c.value: j for j, c in enumerate(rows[hdr_i]) if c.value}
COL_ID, COL_EST, COL_ANIO = hdr["ID"], hdr["Estado_selección"], hdr["Año"]
COL_TIP, COL_IDI = hdr["Tipo_de_documento"], hdr["Idioma"]
COL_MOT = hdr.get("Motivo_exclusión")
if COL_MOT is None:  # añadir columna si no existe
    COL_MOT = ws.max_column
    ws.cell(row=hdr_i + 1, column=COL_MOT, value="Motivo_exclusión")
COL_NOTA = hdr.get("Nota_cribado")
if COL_NOTA is None:
    COL_NOTA = COL_MOT + 1
    ws.cell(row=hdr_i + 1, column=COL_NOTA, value="Nota_cribado")

APTO = {"article", "review", "article; early access"}
RE_TIPO_MALO = re.compile(r"corrigendum|erratum|editorial|proceedings|book chapter|book\b|conference paper|note\b|letter", re.I)
RE_TIPO_MALO_TIT = re.compile(r"^corrigendum|retraction|^proceedings of|^handbook of research", re.I)

def clasificar(idv, anio, tipo, idioma):
    """Devuelve (estado, motivo, nota)."""
    dec = DEC[idv]
    tema_ok = TEMAF[idv]["tema_ok"]
    g = GE[idv]
    # E10 retractado (bandera de Fase 3 / aviso de retraction)
    if idv == "DF-0037" or "retract" in str(tipo).lower():
        return "Excluido_título", "E10_Articulo_retractado", "aviso de retraction / erratum (bandera Fase 3)"
    if dec == "INC":
        if idv in ANTECEDENTES:
            return "Antecedente", "", ANTECEDENTES[idv]
        if idv in PENDIENTES:
            return "Pendiente_texto_completo", "", PENDIENTES[idv]
        # controles de seguridad
        if anio and int(anio) < 2016:
            return "Pendiente_texto_completo", "", "año anterior a 2016 — verificar en texto completo"
        return "Potencialmente_elegible", "", "cumple tema y población visibles en título/abstract"
    # exclusiones en orden secuencial
    if str(dec) in E_MAP and str(dec) != "M1" and str(dec) != "M2":
        return "Excluido_título", E_MAP[str(dec)], "metadato objetivo (tipo/año/idioma)"
    if anio and int(anio) < 2016:
        return "Excluido_título", "E6_Fecha_fuera_periodo", f"año {anio} < 2016"
    if idioma and str(idioma).strip().lower().startswith("otro"):
        return "Excluido_abstract", "E5_Idioma_no_incluido", "idioma fuera de ES/EN/PT"
    if not tema_ok:
        return "Excluido_abstract" if g["abstract_len"] > 0 else "Excluido_título", "E1_Fuera_de_tema", \
            "sin DFL explícito ni EF/AF con contexto digital"
    if str(dec) == "M2":
        return "Excluido_abstract" if g["abstract_len"] > 0 else "Excluido_título", "E2_Población_no_secundaria", \
            "población no adolescente (universitarios/adultos/docentes/emprendedores/niños)"
    if tipo and str(tipo).strip() not in APTO and RE_TIPO_MALO.search(str(tipo)):
        return "Excluido_título", "E4_Tipo_documento_no_apto", f"tipo: {str(tipo).strip()}"
    if RE_TIPO_MALO_TIT.search(str(g["titulo"])):
        return "Excluido_título", "E4_Tipo_documento_no_apto", "tipo detectado en el título"
    # residual: sin señales y sin tema -> E1
    return "Excluido_abstract" if g["abstract_len"] > 0 else "Excluido_título", "E1_Fuera_de_tema", \
        "sin DFL explícito ni EF/AF con contexto digital (ruido de búsqueda)"

asig = {}
n_dup = 0
for r in rows[hdr_i + 1:]:
    idv = r[COL_ID].value
    if not idv:
        continue
    idv = str(idv).strip()
    est_dup = str(r[hdr["Estado_duplicado"]].value or "")
    if est_dup != "Único":
        n_dup += 1
        continue
    estado, motivo, nota = clasificar(idv, r[COL_ANIO].value, r[COL_TIP].value, r[COL_IDI].value)
    asig[idv] = {"estado": estado, "motivo": motivo, "nota": nota,
                 "base": str(r[hdr["Base_de_procedencia"]].value or "").strip(),
                 "anio": r[COL_ANIO].value, "titulo": str(r[hdr["Título"]].value or "").strip(),
                 "tipo": str(r[COL_TIP].value or "").strip(), "idioma": str(r[COL_IDI].value or "").strip()}
    c = ws.cell(row=r[0].row, column=COL_EST)
    c.value = estado
    c2 = ws.cell(row=r[0].row, column=COL_MOT)
    c2.value = motivo if motivo else None
    c3 = ws.cell(row=r[0].row, column=COL_NOTA)
    c3.value = nota if nota else None
# los pendientes quedan marcados en la columna de decisión
hdr_cat = {c.value: j for j, c in enumerate(rows[hdr_i]) if c.value}
COL_DEC = hdr_cat.get("Decisión_investigador")
if COL_DEC:
    for r in rows[hdr_i + 1:]:
        idv = r[COL_ID].value
        if idv and str(r[hdr["Estado_duplicado"]].value or "") == "Único":
            cell = ws.cell(row=r[0].row, column=COL_DEC)
            if cell.value in (None, "", "Pendiente"):
                cell.value = "Pendiente"
# añadir E10 al catálogo si falta
cat = wb["Catalogos"]
for r_ in cat.iter_rows(values_only=False):
    for c_ in r_:
        if c_.value == "Motivo_exclusión":
            col, fila0 = c_.column, c_.row
            valores = [cat.cell(row=fila0 + k, column=col).value for k in range(1, 12)]
            if "E10_Articulo_retractado" not in valores:
                for k in range(1, 13):
                    if cat.cell(row=fila0 + k, column=col).value is None:
                        cat.cell(row=fila0 + k, column=col, value="E10_Articulo_retractado")
                        break
wb.save(p)
print(f"Maestra actualizada: {len(asig)} únicos + {n_dup} duplicados intactos")

# ----------------------------------------------------------------- 2. resumen
est_c = Counter(a["estado"] for a in asig.values())
mot_c = Counter(a["motivo"] for a in asig.values() if a["motivo"])
por_base = {}
for idv, a in asig.items():
    por_base.setdefault(a["base"], Counter())[a["estado"]] += 1
print("Estados:", dict(est_c))
print("Motivos:", dict(mot_c))

avanzan = {k: a for k, a in asig.items() if a["estado"] in ("Potencialmente_elegible", "Pendiente_texto_completo", "Antecedente")}
assert len(avanzan) == 48, f"avanzan={len(avanzan)}"
for k, a in avanzan.items():
    g = GE[k]
    a["pais"] = ", ".join(g["paises"]) or "sin país"
    a["region"] = g["region"]

out = {"asignacion": asig, "estados": dict(est_c), "motivos": dict(mot_c),
       "por_base": {b: dict(c) for b, c in por_base.items()}}
json.dump(out, open("/home/z/my-project/scripts/est02_f04_asignacion.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# ----------------------------------------------------------------- 3. Excel F04
from openpyxl.styles import Font, PatternFill, Alignment
H1 = Font(bold=True, size=13, color="1F3864")
HDR = Font(bold=True, color="FFFFFF")
FILL = PatternFill("solid", fgColor="2F5496")
FILL2 = PatternFill("solid", fgColor="D9E2F3")

def hoja_estilo(ws, titulo, anchos):
    ws.cell(row=1, column=2, value=titulo).font = H1
    for j, w in enumerate(anchos, start=2):
        ws.column_dimensions[openpyxl.utils.get_column_letter(j)].width = w

wb2 = openpyxl.Workbook()
ws1 = wb2.active; ws1.title = "Cribado_493"
hoja_estilo(ws1, "Cribado título/abstract — 493 registros únicos (ámbito GLOBAL; cribado ejecutado 17-dic-2026; regla conservadora: la duda avanza)", 
            [10, 8, 7, 12, 14, 12, 22, 12, 11, 9, 9, 26, 24, 60])
cab1 = ["ID", "Año", "Base", "Tipo_de_documento", "Idioma", "País_afiliación", "Región", 
        "Estado_selección", "Motivo_exclusión", "Tema_DFL_digital", "Abstract_disponible", "Nota_cribado", "Decisión_investigador", "Título"]
for j, h in enumerate(cab1, start=2):
    c = ws1.cell(row=3, column=j, value=h); c.font = HDR; c.fill = FILL; c.alignment = Alignment(wrap_text=True)
fila = 4
for idv in sorted(asig):
    a = asig[idv]; g = GE[idv]
    vals = [idv, a["anio"], a["base"], a["tipo"], a["idioma"], ", ".join(g["paises"]) or "sin país", g["region"], a["estado"], a["motivo"] or "",
            "Sí" if TEMAF[idv]["tema_ok"] else "No", "Sí" if g["abstract_len"] > 0 else "No",
            a["nota"], "Pendiente", a["titulo"]]
    for j, v in enumerate(vals, start=2):
        ws1.cell(row=fila, column=j, value=v)
    if a["estado"] in ("Potencialmente_elegible", "Pendiente_texto_completo", "Antecedente"):
        ws1.cell(row=fila, column=2).fill = FILL2
    fila += 1
ws1.freeze_panes = "B4"

ws2 = wb2.create_sheet("Exclusiones_por_motivo")
hoja_estilo(ws2, "Exclusiones del cribado por motivo (445 registros; cada registro con un único motivo primario, en orden E10>E4>E6>E5>E1>E2)",
            [26, 10, 70])
cab2 = ["Motivo_exclusión", "N", "Ejemplos (IDs)"]
for j, h in enumerate(cab2, start=2):
    c = ws2.cell(row=3, column=j, value=h); c.font = HDR; c.fill = FILL
fila = 4
DESC = {"E1_Fuera_de_tema": "Sin DFL explícito ni EF/AF con contexto digital (EF general, inclusión financiera, temas ajenos, ruido de la búsqueda)",
        "E2_Población_no_secundaria": "Universitarios, adultos, emprendedores, docentes como población, niños/primaria",
        "E4_Tipo_documento_no_apto": "Congresos/proceedings, libros/handbooks, corrigenda/errata",
        "E6_Fecha_fuera_periodo": "Publicado antes de 2016",
        "E5_Idioma_no_incluido": "Idioma fuera de ES/EN/PT",
        "E10_Articulo_retractado": "Artículo retractado / aviso de retraction"}
for m in ["E1_Fuera_de_tema", "E2_Población_no_secundaria", "E4_Tipo_documento_no_apto", "E6_Fecha_fuera_periodo", "E5_Idioma_no_incluido", "E10_Articulo_retractado"]:
    ids = sorted(k for k, a in asig.items() if a["motivo"] == m)
    ws2.cell(row=fila, column=2, value=m)
    ws2.cell(row=fila, column=3, value=len(ids))
    ws2.cell(row=fila, column=4, value=", ".join(ids[:12]) + ("…" if len(ids) > 12 else ""))
    ws2.cell(row=fila, column=4).alignment = Alignment(wrap_text=True)
    fila += 1
ws2.cell(row=fila + 1, column=2, value="Total excluidos").font = Font(bold=True)
ws2.cell(row=fila + 1, column=3, value=sum(mot_c.values())).font = Font(bold=True)

ws3 = wb2.create_sheet("Avanzan_48")
hoja_estilo(ws3, "Registros que avanzan a texto completo (Fase 5) — 47 elegibles/pendientes + 1 antecedente",
            [10, 8, 12, 26, 11, 11, 70, 60])
cab3 = ["ID", "Año", "Base", "País_afiliación", "Región", "Estado_selección", "Título", "Condición / nota"]
for j, h in enumerate(cab3, start=2):
    c = ws3.cell(row=3, column=j, value=h); c.font = HDR; c.fill = FILL; c.alignment = Alignment(wrap_text=True)
fila = 4
for idv in sorted(avanzan):
    a = avanzan[idv]
    for j, v in enumerate([idv, a["anio"], a["base"], a["pais"], a["region"], a["estado"], a["titulo"], a["nota"]], start=2):
        ws3.cell(row=fila, column=j, value=v)
    ws3.cell(row=fila, column=2).fill = FILL2
    fila += 1
wb2.save(f"{R}/04_SELECCION/F04_Seleccion_titulo_abstract.xlsx")
print("Guardado F04_Seleccion_titulo_abstract.xlsx")
