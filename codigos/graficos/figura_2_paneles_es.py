#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figura 2 del manuscrito en español (2A-2D) a 300 dpi: por año, por país de la muestra, por
diseño metodológico y frecuencias de códigos C/R/O en tres paneles.
Datos leídos de est02_f07_datos.json, que sale directo de la matriz de resultados
(F06_Matriz_resultados.xlsx) — regla del programa: las figuras se generan SOLO desde esa matriz,
nunca a mano. n = 15 estudios primarios.
Este bloque está extraído tal cual de la fase 7 (est02_f07_construir.py) para dejar un script
independiente de solo figuras."""
import os
from collections import Counter, OrderedDict
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

fm.fontManager.addfont('/usr/share/fonts/truetype/chinese/NotoSansSC-Regular.ttf')
plt.rcParams['font.sans-serif'] = ['Noto Sans SC', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

D = json.load(open("/home/z/my-project/scripts/est02_f07_datos.json"))
RP = D["Resultados_por_estudio"]["data"]
OUT = "/home/z/my-project/download/PROGRAMA_REVISIONES_SISTEMATICAS/INVESTIGACION_02_ALFABETIZACION_FINANCIERA_DIGITAL/07_RESULTADOS"
os.makedirs(OUT, exist_ok=True)

anios = OrderedDict(sorted(Counter(r["Año"] for r in RP).items()))
pais = Counter(r["País (normalizado)"] for r in RP)
pais = OrderedDict(sorted(pais.items(), key=lambda x: -x[1]))
diseno = Counter(r["Diseño (normalizado)"] for r in RP)
diseno = OrderedDict(sorted(diseno.items(), key=lambda x: -x[1]))

# cuenta cuántos estudios marcan cada código (C1..C7, R1..R4, O1..O8); el 0 es "sin X documentada"
def codos(col, prefijo):
    cc = {}
    for r in RP:
        for c in str(r[col]).split(","):
            c = c.strip()
            if c.startswith(prefijo) and c[-1] != "0" and len(c) == 2:
                cc[c] = cc.get(c, 0) + 1
    return cc

comp = codos("OE3: competencias (códigos)", "C")
ries = codos("OE4: riesgos (códigos)", "R")
oportun = codos("OE5: oportunidades (códigos)", "O")
r0 = sorted(r["ID"] for r in RP if "R0" in str(r["OE4: riesgos (códigos)"]))

NEGRO = "#1A1A1A"; GRIS_OSC = "#3F3F3F"; GRIS_BORDE = "#B3B3B3"

def estilo(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=9)

# --- Figura 2A: por año
fig, ax = plt.subplots(figsize=(7.6, 4.4), constrained_layout=True)
ax.bar(list(anios.keys()), list(anios.values()), color=GRIS_OSC, edgecolor="white")
ax.set_title("Figura 2A. Estudios por año de publicación (n = 15)", fontsize=12, color=NEGRO, fontweight="bold")
ax.grid(axis="y", alpha=0.3, color=GRIS_BORDE); ax.set_axisbelow(True)
ax.set_ylabel("Estudios", fontsize=10)
for i, v in enumerate(anios.values()):
    ax.text(i, v + 0.08, str(v), ha="center", fontsize=9, color=GRIS_OSC)
ax.set_ylim(0, max(anios.values()) + 0.8)
estilo(ax)
fig.savefig(f"{OUT}/Figura_2A_Estudios_por_anio_300dpi.png", dpi=300)
plt.close(fig)

# --- Figura 2B: por país/contexto
items = list(pais.items())
fig, ax = plt.subplots(figsize=(7.6, 5.6), constrained_layout=True)
ax.barh([k for k, _ in items][::-1], [v for _, v in items][::-1], color=GRIS_OSC, edgecolor="white")
ax.set_title("Figura 2B. Estudios por país o contexto de la muestra (n = 15)", fontsize=12, color=NEGRO, fontweight="bold")
ax.grid(axis="x", alpha=0.3, color=GRIS_BORDE); ax.set_axisbelow(True)
ax.set_xlabel("Estudios", fontsize=10)
for i, v in enumerate([v for _, v in items][::-1]):
    ax.text(v + 0.08, i, str(v), va="center", fontsize=9, color=GRIS_OSC)
ax.set_xlim(0, max(pais.values()) + 0.6)
estilo(ax)
fig.savefig(f"{OUT}/Figura_2B_Estudios_por_pais_300dpi.png", dpi=300)
plt.close(fig)

# --- Figura 2C: por diseño
items = list(diseno.items())
fig, ax = plt.subplots(figsize=(7.6, 4.6), constrained_layout=True)
ax.barh([k for k, _ in items][::-1], [v for _, v in items][::-1], color=GRIS_OSC, edgecolor="white")
ax.set_title("Figura 2C. Diseño metodológico de los estudios (n = 15)", fontsize=12, color=NEGRO, fontweight="bold")
ax.grid(axis="x", alpha=0.3, color=GRIS_BORDE); ax.set_axisbelow(True)
ax.set_xlabel("Estudios", fontsize=10)
for i, v in enumerate([v for _, v in items][::-1]):
    ax.text(v + 0.06, i, str(v), va="center", fontsize=9, color=GRIS_OSC)
ax.set_xlim(0, max(diseno.values()) + 0.6)
estilo(ax)
fig.savefig(f"{OUT}/Figura_2C_Diseno_de_estudio_300dpi.png", dpi=300)
plt.close(fig)

# --- Figura 2D: frecuencias de códigos en 3 paneles
fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.6), constrained_layout=True)
paneles = [
    (axes[0], comp, "Panel A. Competencias (OE3)"),
    (axes[1], ries, "Panel B. Riesgos (OE4)"),
    (axes[2], oportun, "Panel C. Oportunidades (OE5)"),
]
for ax, cc, tit in paneles:
    ks = sorted(cc.items(), key=lambda x: x[1])
    ax.barh([k for k, _ in ks], [v for _, v in ks], color=GRIS_OSC, edgecolor="white")
    ax.set_title(tit + " (n = 15)", fontsize=11, color=NEGRO, fontweight="bold")
    ax.grid(axis="x", alpha=0.3, color=GRIS_BORDE); ax.set_axisbelow(True)
    ax.set_xlabel("Estudios", fontsize=9)
    ax.set_ylim(-0.7, len(ks) - 0.3)
    for i, (k, v) in enumerate(ks):
        ax.text(v + 0.08, i, str(v), va="center", fontsize=8.5, color=GRIS_OSC)
    ax.set_xlim(0, max(cc.values()) + 1.2)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8.5)
fig.savefig(f"{OUT}/Figura_2D_Frecuencia_de_codigos_300dpi.png", dpi=300)
plt.close(fig)
print("OK figuras 300 dpi")
print("R0 (sin riesgos documentados):", r0)
print("R4 (criptoactivos):", ries.get("R4", 0), "| C0:", comp.get("C0", 0), "| O0:", oportun.get("O0", 0))
