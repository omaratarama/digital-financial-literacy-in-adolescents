#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figura 2 en inglés (Figure 2A-2D) para el manuscrito EN: año, país de la muestra, diseño y
frecuencias de códigos C/R/O en tres paneles. Mismos datos y estilo que la versión en español;
títulos y categorías traducidos con diccionarios fijos para que la traducción sea determinista.
n = 15 estudios primarios. El chequeo final imprime R0/R4/C0/O0 para confirmar contra la matriz
que nada se movió (R4 = 0: ningún estudio trata criptoactivos).
"""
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
OUT = "/home/z/my-project/download/PROGRAMA_REVISIONES_SISTEMATICAS/INVESTIGACION_02_ALFABETIZACION_FINANCIERA_DIGITAL/07_RESULTADOS/EN"
os.makedirs(OUT, exist_ok=True)

PAIS_EN = {
    "Australia": "Australia", "Bélgica": "Belgium", "Eslovaquia": "Slovakia",
    "España": "Spain", "Estados Unidos": "United States", "Finlandia": "Finland",
    "Indonesia": "Indonesia", "Malasia": "Malaysia",
    "Multinacional (14 economías)": "Multinational (14 economies)",
    "Multinacional (8 países europeos)": "Multinational (8 European countries)",
    "Nigeria": "Nigeria", "Perú": "Peru", "República Checa": "Czech Republic",
}
DISENO_EN = {
    "Cualitativo": "Qualitative",
    "Cuantitativo (datos secundarios/modelización)": "Quantitative (secondary data/modeling)",
    "Cuantitativo (encuesta)": "Quantitative (survey)",
    "Experimental o cuasi-experimental": "Experimental or quasi-experimental",
    "Mixto": "Mixed",
    "Teórico/conceptual": "Theoretical/conceptual",
}

anios = OrderedDict(sorted(Counter(r["Año"] for r in RP).items()))
pais = Counter(PAIS_EN[r["País (normalizado)"]] for r in RP)
pais = OrderedDict(sorted(pais.items(), key=lambda x: -x[1]))
diseno = Counter(DISENO_EN[r["Diseño (normalizado)"]] for r in RP)
diseno = OrderedDict(sorted(diseno.items(), key=lambda x: -x[1]))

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

NEGRO = "#1A1A1A"; GRIS_OSC = "#3F3F3F"; GRIS_BORDE = "#B3B3B3"

def estilo(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=9)

# --- Figure 2A: by year
fig, ax = plt.subplots(figsize=(7.6, 4.4), constrained_layout=True)
ax.bar(list(anios.keys()), list(anios.values()), color=GRIS_OSC, edgecolor="white")
ax.set_title("Figure 2A. Studies by publication year (n = 15)", fontsize=12, color=NEGRO, fontweight="bold")
ax.grid(axis="y", alpha=0.3, color=GRIS_BORDE); ax.set_axisbelow(True)
ax.set_ylabel("Studies", fontsize=10)
for i, v in enumerate(anios.values()):
    ax.text(i, v + 0.08, str(v), ha="center", fontsize=9, color=GRIS_OSC)
ax.set_ylim(0, max(anios.values()) + 0.8)
estilo(ax)
fig.savefig(f"{OUT}/Figura_2A_Studies_by_year_300dpi.png", dpi=300)
plt.close(fig)

# --- Figure 2B: by sample country
items = list(pais.items())
fig, ax = plt.subplots(figsize=(7.6, 5.6), constrained_layout=True)
ax.barh([k for k, _ in items][::-1], [v for _, v in items][::-1], color=GRIS_OSC, edgecolor="white")
ax.set_title("Figure 2B. Studies by sample country or context (n = 15)", fontsize=12, color=NEGRO, fontweight="bold")
ax.grid(axis="x", alpha=0.3, color=GRIS_BORDE); ax.set_axisbelow(True)
ax.set_xlabel("Studies", fontsize=10)
for i, v in enumerate([v for _, v in items][::-1]):
    ax.text(v + 0.08, i, str(v), va="center", fontsize=9, color=GRIS_OSC)
ax.set_xlim(0, max(pais.values()) + 0.6)
estilo(ax)
fig.savefig(f"{OUT}/Figura_2B_Studies_by_country_300dpi.png", dpi=300)
plt.close(fig)

# --- Figure 2C: by design
items = list(diseno.items())
fig, ax = plt.subplots(figsize=(7.6, 4.6), constrained_layout=True)
ax.barh([k for k, _ in items][::-1], [v for _, v in items][::-1], color=GRIS_OSC, edgecolor="white")
ax.set_title("Figure 2C. Methodological design of the studies (n = 15)", fontsize=12, color=NEGRO, fontweight="bold")
ax.grid(axis="x", alpha=0.3, color=GRIS_BORDE); ax.set_axisbelow(True)
ax.set_xlabel("Studies", fontsize=10)
for i, v in enumerate([v for _, v in items][::-1]):
    ax.text(v + 0.06, i, str(v), va="center", fontsize=9, color=GRIS_OSC)
ax.set_xlim(0, max(diseno.values()) + 0.6)
estilo(ax)
fig.savefig(f"{OUT}/Figura_2C_Study_design_300dpi.png", dpi=300)
plt.close(fig)

# --- Figure 2D: code frequencies in 3 panels
fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.6), constrained_layout=True)
paneles = [
    (axes[0], comp, "Panel A. Competencies (SO3)"),
    (axes[1], ries, "Panel B. Risks (SO4)"),
    (axes[2], oportun, "Panel C. Opportunities (SO5)"),
]
for ax, cc, tit in paneles:
    ks = sorted(cc.items(), key=lambda x: x[1])
    ax.barh([k for k, _ in ks], [v for _, v in ks], color=GRIS_OSC, edgecolor="white")
    ax.set_title(tit + " (n = 15)", fontsize=11, color=NEGRO, fontweight="bold")
    ax.grid(axis="x", alpha=0.3, color=GRIS_BORDE); ax.set_axisbelow(True)
    ax.set_xlabel("Studies", fontsize=9)
    ax.set_ylim(-0.7, len(ks) - 0.3)
    for i, (k, v) in enumerate(ks):
        ax.text(v + 0.08, i, str(v), va="center", fontsize=8.5, color=GRIS_OSC)
    ax.set_xlim(0, max(cc.values()) + 1.2)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8.5)
fig.savefig(f"{OUT}/Figura_2D_Code_frequency_300dpi.png", dpi=300)
plt.close(fig)
print("OK EN figures 300 dpi")
print("R0:", sum(1 for r in RP if "R0" in str(r["OE4: riesgos (códigos)"])), "| R4:", ries.get("R4", 0), "| C0:", comp.get("C0", 0), "| O0:", oportun.get("O0", 0))
