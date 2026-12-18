#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Paso de higiene de la maestra: los 321 duplicados exactos no deben verse como "Pendiente de
cribar" (confunde al revisar estados). Renombra su estado a "Duplicado (retirado antes del
cribado)", limpia los motivos residuales "no" y al final re-lee el archivo para verificar los
conteos por estado.
"""
import openpyxl
from collections import Counter

R = "/home/z/my-project/download/PROGRAMA_REVISIONES_SISTEMATICAS/INVESTIGACION_02_ALFABETIZACION_FINANCIERA_DIGITAL/03_BASE_BIBLIOGRAFICA/F03_Base_maestra.xlsx"

wb = openpyxl.load_workbook(R)
ws = wb["Base_maestra"]
rows = list(ws.iter_rows(values_only=True))
ei = next(i for i, r in enumerate(rows[:10]) if any(str(c).strip() == "ID" for c in r[:6] if c))
enc = [str(c) if c else "" for c in rows[ei]]
col = {h: j for j, h in enumerate(enc)}
n_dup, n_mot = 0, 0
for i, r in enumerate(rows[ei + 1:], start=ei + 1):
    if str(r[col["Estado_duplicado"]]) != "Único":
        # fila de duplicado exacto
        ws.cell(row=i + 1, column=col["Estado_selección"] + 1, value="Duplicado (retirado antes del cribado)")
        n_dup += 1
        if str(r[col["Motivo_exclusión"]]) in ("no", "None"):
            ws.cell(row=i + 1, column=col["Motivo_exclusión"] + 1, value="")
            n_mot += 1
wb.save(R)
print(f"Duplicados renombrados: {n_dup} | motivos 'no' limpiados: {n_mot}")

# verificar
wb2 = openpyxl.load_workbook(R, read_only=True, data_only=True)
ws2 = wb2["Base_maestra"]
rows2 = list(ws2.iter_rows(values_only=True))
d = [r for r in rows2[ei + 1:] if r[col["ID"]]]
es = Counter(str(r[col["Estado_selección"]]) for r in d if str(r[col["Estado_duplicado"]]) == "Único")
print("Estados (únicos):", dict(es), "| suma:", sum(es.values()))
esd = Counter(str(r[col["Estado_selección"]]) for r in d if str(r[col["Estado_duplicado"]]) != "Único")
print("Estados (duplicados):", dict(esd))
