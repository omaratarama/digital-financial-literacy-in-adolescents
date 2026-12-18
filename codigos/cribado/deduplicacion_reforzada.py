#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deduplicación reforzada del programa (lección L2 del estudio 01). Uso:

    python deduplicacion_reforzada.py <carpeta_del_estudio>

Correr sobre la base maestra ANTES del cribado. Busca tres cosas que el dedup clásico no ve:
- registros con el mismo DOI exacto aunque el resto del metadato difiera,
- títulos iguales una vez quitadas tildes y puntuación,
- versiones en otro idioma de la misma obra (nos pasó de verdad: una misma obra en Uniciencia
  con DOI idéntico, y una versión inglesa del original portugués en Educação e Pesquisa).

No consolida nada por su cuenta: solo señala candidatos en F03_Duplicados_reforzado.xlsx para
revisar a mano antes de fusionar. En el estudio 02 la deduplicación corre integrada en el pipeline de la
fase 3 (base_maestra_dedup.py); este script queda como chequeo independiente para cualquier estudio.
"""
import os, re, sys, unicodedata
import openpyxl
from openpyxl import Workbook
from openpyxl.utils import get_column_letter

def norm_doi(s):
    if not s:
        return ""
    s = str(s).strip().lower()
    s = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", s)
    return s.strip()

def norm_titulo(s):
    if not s:
        return ""
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def localizar_columnas(ws):
    """Encuentra la fila de encabezados y el índice de cada columna clave."""
    for fila in ws.iter_rows(min_row=1, max_row=8):
        cabeceras = []
        for i, c in enumerate(fila, start=1):
            v = str(c.value).strip().lower() if c.value is not None else ""
            cabeceras.append((get_column_letter(i), v))
        unidas = " ".join(v for _, v in cabeceras)
        if "doi" in unidas and ("título" in unidas or "titulo" in unidas):
            mapa = {}
            for letra, v in cabeceras:
                if v in ("id",) or v.startswith("id "):
                    mapa.setdefault("id", letra)
                elif "título" in v or v == "titulo":
                    mapa.setdefault("titulo", letra)
                elif v == "año" or v == "ano":
                    mapa.setdefault("anio", letra)
                elif v == "doi" or ("doi" in v and "normalizado" not in v):
                    mapa.setdefault("doi", letra)
                elif "idioma" in v:
                    mapa.setdefault("idioma", letra)
                elif v.startswith("base") or v == "base_de_procedencia":
                    mapa.setdefault("base", letra)
            return fila[0].row, mapa
    return None, None

def leer_registros(ruta):
    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb[wb.sheetnames[0]]
    fila_h, mapa = localizar_columnas(ws)
    if not mapa or "titulo" not in mapa:
        raise SystemExit("No encontré las columnas DOI/Título en la base maestra; revise el archivo.")
    registros = []
    for fila in ws.iter_rows(min_row=fila_h + 1, values_only=False):
        def val(clave):
            letra = mapa.get(clave)
            return fila[openpyxl.utils.column_index_from_string(letra) - 1].value if letra else None
        # celdas combinadas: tomar el valor de la celda real si corresponde
        titulo = val("titulo")
        if titulo is None or str(titulo).strip() == "":
            continue
        registros.append(dict(
            id=val("id"), titulo=str(titulo).strip(), anio=val("anio"),
            doi=norm_doi(val("doi")), idioma=val("idioma"), base=val("base"),
            fila=fila[0].row))
    return registros, mapa

def agrupar(registros, clave):
    grupos = {}
    for r in registros:
        k = clave(r)
        if k:
            grupos.setdefault(k, []).append(r)
    return {k: v for k, v in grupos.items() if len(v) > 1}

def main():
    base = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    base = os.path.abspath(base)
    ruta = os.path.join(base, "03_BASE_BIBLIOGRAFICA", "F03_Base_maestra.xlsx")
    if not os.path.isfile(ruta):
        raise SystemExit("No existe " + ruta + " — ejecute este script tras construir la base maestra.")
    registros, _ = leer_registros(ruta)
    print(f"DEDUPLICACIÓN REFORZADA — {os.path.basename(base)}: {len(registros)} registros")

    hallazgos = []
    # a) DOI idéntico
    for k, grp in sorted(agrupar(registros, lambda r: r["doi"]).items()):
        hallazgos.append(dict(tipo="DOI idéntico", clave=k,
                              registros=[(r["id"], r["titulo"][:80], r["idioma"], r["base"]) for r in grp]))
    # b) mismo título normalizado
    for k, grp in sorted(agrupar(registros, lambda r: norm_titulo(r["titulo"])).items()):
        idiomas = {str(r["idioma"] or "").strip() for r in grp}
        tipo = "Versión lingüística de la misma obra" if len(idiomas) > 1 else "Mismo título normalizado"
        hallazgos.append(dict(tipo=tipo, clave=grp[0]["titulo"][:60],
                              registros=[(r["id"], r["titulo"][:80], r["idioma"], r["base"]) for r in grp]))
    # c) mismo título + año (por si el título cambió levemente entre versiones)
    vistos = {norm_titulo(h["clave"]) for h in hallazgos}
    for k, grp in sorted(agrupar(registros, lambda r: f"{norm_titulo(r['titulo'])}|{r['anio']}").items()):
        if norm_titulo(k.split("|")[0]) in vistos:
            continue
        hallazgos.append(dict(tipo="Mismo título + año", clave=k,
                              registros=[(r["id"], r["titulo"][:80], r["idioma"], r["base"]) for r in grp]))

    print(f"  Grupos sospechosos: {len(hallazgos)}")
    for h in hallazgos[:40]:
        print(f"    - [{h['tipo']}] {h['clave']}")
        for reg in h["registros"]:
            print(f"        {reg[0]} | {reg[1]} | {reg[2]} | {reg[3]}")
    if len(hallazgos) > 40:
        print(f"    ... y {len(hallazgos) - 40} grupos más (ver el informe xlsx)")

    wb = Workbook()
    ws = wb.active
    ws.title = "Resumen"
    ws.append(["Deduplicación reforzada", os.path.basename(base)])
    ws.append(["Registros revisados", len(registros)])
    ws.append(["Grupos sospechosos", len(hallazgos)])
    ws.append(["Nota", "Candidatos señalados por DOI exacto, título normalizado y versiones lingüísticas. La consolidación se revisa a mano antes de fusionar."])
    ws2 = wb.create_sheet("Hallazgos")
    ws2.append(["Tipo", "Clave", "ID", "Título", "Idioma", "Base"])
    for h in hallazgos:
        for reg in h["registros"]:
            ws2.append([h["tipo"], h["clave"], reg[0], reg[1], reg[2], reg[3]])
    salida = os.path.join(base, "03_BASE_BIBLIOGRAFICA", "F03_Duplicados_reforzado.xlsx")
    wb.save(salida)
    print(f"  Informe guardado: {salida}")

if __name__ == "__main__":
    main()
