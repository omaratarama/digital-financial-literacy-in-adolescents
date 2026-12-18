# Estudio 02 — Alfabetización financiera digital en adolescentes: competencias, riesgos y oportunidades educativas

README del estudio: qué es, cómo se buscó, cómo se cribó y cómo se construyó todo, desde el
piloto de viabilidad hasta el manuscrito final. Corpus final: **15 estudios primarios**
(+1 antecedente teórico, DF-0051).

## Qué hay en esta carpeta

| Carpeta | Contenido |
|---|---|
| `Manuscritos/` | Artículo en español y en inglés, solo HTML autocontenidos (imágenes embebidas) |
| `graficos/ES`, `graficos/EN` | Figura 1 (PRISMA 2020 FINAL) y Figuras 2A–2D a 300 dpi, en los dos idiomas |
| `tablas/ES`, `tablas/EN` | Matriz de extracción original (15×22), matriz de resultados (15×31) y Tablas 1–6 para copiar |
| `codigos/` | Scripts de búsquedas, cribado y gráficos (detalle en `codigos/README.md`) |

---

## 1. Delimitación y piloto (fase 1)

Decisiones D01–D05 validadas al abrir el estudio (16-dic-2026): ventana 2016–2026 (D01),
**ámbito GLOBAL** sin restricción geográfica (D02), SciELO solo con el bloque de tema por
limitaciones de su interfaz (D03), idiomas ES/EN/PT, revisor único declarado.
Antes de congelar el protocolo se corrió un **piloto de viabilidad** con conteos reales en
OpenAlex y ERIC (`codigos/busquedas/piloto_viabilidad.py`): el término central
*"digital financial literacy"* por sí solo recupera muy poco, por lo que la ecuación amplia
combina EF general + contexto digital. Los conteos del piloto son de viabilidad y no se citan
como resultados.

## 2. Búsqueda (fases 2–3)

**Cinco bases (Scopus, WoS, ERIC, SciELO + OpenAlex como soporte del piloto), ventana 2016–2026,
idiomas ES/EN/PT, Article + Review.** Bloques conceptuales (v1.0 con D01–D05 validadas):

- **A1 · término central**: `"digital financial literacy" OR "digital financial education" OR "digital financial capability" OR "digital financial knowledge" OR "fintech literacy"` (+ variantes es/pt, sin y con tilde)
- **A2 · EF general**: `"financial literacy" OR "financial education" OR "financial capability" OR "financial knowledge" OR "financial competence"` (+ variantes es/pt)
- **D · contexto digital** (solo en la amplia): `digital OR online OR fintech OR "mobile banking" OR "mobile payment" OR "digital payment" OR "digital wallet" OR "e-wallet" OR cryptocurrency ...` (+ términos es/pt)
- **B · población**: `"secondary school*" OR "secondary education" OR "high school*" OR adolesc* OR teen*` (+ equivalentes es/pt)
- **C · contexto escolar** (solo en la específica)

**Ecuaciones ejecutadas:**

- Scopus — amplia: `TITLE-ABS-KEY ( ( A1 ) OR ( ( A2 ) AND ( D ) ) ) AND ( B ) AND PUBYEAR > 2015 AND PUBYEAR < 2027`; específica: `TITLE-ABS-KEY ( ( A1 ) AND ( B ) AND ( C ) ) AND PUBYEAR > 2015 AND PUBYEAR < 2027`. Filtros del panel: idioma EN/ES/PT, Article + Review.
- Web of Science (Core Collection) — amplia: `TS=( ( A1 ) OR ( ( A2 ) AND ( D ) ) ) AND ( B )`; específica: `TS=( A1 AND B AND C )`; Timespan 2016-2026 (o `AND PY=(2016-2026)`, una sola de las dos).
- ERIC — API pública oficial (URLs deterministas y reproducibles, `codigos/busquedas/eric_api.py`):
  descriptores + amplia + específica como control, con `AND peerreviewed:T AND publicationdateyear:[2016 TO 2026]`.
- SciELO (manual) — formulario avanzado, una búsqueda por idioma; Línea 1 = tema (A1 OR A2),
  Línea 2 = población (B), filtro de año 2016–2026. El bloque D no se aplica en SciELO por
  limitaciones de la interfaz (D03); el cribado compensa.

Las ecuaciones literales completas (línea única pegable) quedaron congeladas en el protocolo
de búsqueda; las de ERIC se construyen y ejecutan con `codigos/busquedas/eric_api.py`.

**Ejecución y conteos** (16-dic-2026; ejecuciones RB-01..RB-10 del registro de búsquedas):

| Base | Registros |
|---|---|
| Scopus amplia / específica | 88 / 3 |
| WoS amplia / específica | 43 / 3 |
| ERIC descriptores / amplia / control | 127 / 9 / 1 |
| SciELO es / pt / en | 172 / 100 / 269 |
| **Total importado** | **814** |

Desviaciones documentadas como banderas en la maestra (no corregidas a mano, sino marcadas):
exportaciones Scopus/WoS sin filtros de panel (incluye conference, chapters y otras lenguas),
WoS sin Timespan (1 registro de 2012) y SciELO solo Línea 1 sin filtro de año (33 pre-2016).
Todas quedan sujetas a los criterios E4/E5/E6 en el cribado.

**Deduplicación reforzada** (`codigos/cribado/base_maestra_dedup.py`): union-find por DOI
normalizado, título normalizado y pid SciELO, más segunda pasada (L2) que fusiona pares con
título ≥ 0.95 y abstract casi idéntico (≥ 0.98) — el caso típico Scopus vs ERIC. Resultado:
**814 → 493 únicos** (Scopus 87 · WoS 11 · ERIC 123 · SciELO 272) + 321 duplicados exactos;
36 coincidencias inter-base por DOI, 13 por título, 3 variantes, 269 por pid SciELO y **0 dudosos**.

**Geolocalización** (`codigos/cribado/geolocalizacion.py`): país de los 493 por afiliaciones,
OpenAlex (DOI o título) y colección SciELO, con checkpoint. Comparación de escenarios:
Global 493→48 · América 285→13 · Iberoamérica 243→8 · América Latina 225→6. El ámbito quedó
en **GLOBAL** (D02) y el cribado corrió sobre los 493.

## 3. Cribado (fase 4)

Criterios **E1–E12** (misma taxonomía del programa). El cribado T/A se formalizó con
`codigos/cribado/cribado_titulo_abstract.py`, con **un único motivo por registro** en orden
secuencial: E10 retractado > E4 tipo > E6 fecha > E5 idioma > E1 tema > E2 población.

Reglas aplicadas: bandera de tema (DFL explícito, o EF/AF con contexto digital), población con
riesgo invertido (la duda se marca y se excluye solo con evidencia) y **revisión manual de los
210 registros ambiguos**. Regla conservadora: la duda avanza; 17 registros pasan como pendientes
con su condición escrita en la nota (p. ej. "verificar edad real de los usuarios").

**Resultado: 445 excluidos (E1 344 · E2 66 · E6 21 · E4 11 · E5 2 · E10 1) y 48 avanzan**
(30 potenciales + 17 pendientes con condición + 1 antecedente DF-0051).

## 4. Texto completo (fase 5)

Recuperación en **5 pasadas / 10 rutas** (Unpaywall/OpenAlex/SciELO → Semantic Scholar/Crossref/
fatcat/OpenAIRE/landing → curl + galley OJS → navegador real Playwright → Wayback Machine):
**21 de 48 PDFs válidos** (20 primarios + 1 antecedente). Los 27 restantes están tras paywalls o
bloqueos anti-bot consistentes (Wiley, Sage, T&F, Elsevier, IEEE, IGI, Sciendo y OJS con
Cloudflare) y se descartaron con `E8_Texto_no_recuperable`, documentados uno a uno (motivo y
enlace) en el acta de descargas.

Elegibilidad leyendo el texto íntegro de los 20 primarios: 5 exclusiones
(DF-0032 por E5 húngaro · DF-0095/DF-0107/DF-0279 por E1 sin componente digital · DF-0399 por
E2 universitarios). **Corpus final: 15 estudios incluidos** (+1 antecedente para el marco teórico).

## 5. Extracción, resultados y figuras (fases 6–7)

- Matriz de extracción original (15×22 campos + hoja del antecedente OE0, hoy
  `tablas/ES/Matriz_extraccion_original.xlsx`) y matriz de resultados (15×31, hoy
  `tablas/ES/Matriz_resultados.xlsx`) codificada por OE1–OE6 con normalizados. Extracción
  verificada por muestreo contra los PDFs.
- Fase 7 generada **SOLO desde la matriz de resultados** (regla del programa): Tablas 1–6,
  frecuencias de códigos, agregados OE1 y bibliografía de los 15 + antecedente, además del
  informe de resultados y del documento de vacíos de investigación (V1–V7 con agenda de 6
  preguntas).
- Frecuencias verificadas: competencias 42 marcas (C7 11 · C1 10 · C2 9 · C3 5 · C5 4 · C4 2 · C6 1),
  riesgos 17 marcas en 10 estudios + R0 en 5 (criptoactivos R4 = 0), oportunidades 47 marcas
  (O1 10 · O3 8 · O2 7 · O4 6 · O5 6 · O6 4 · O8 4 · O7 2).

## 6. Gráficos

- **Figura 1 — PRISMA 2020 FINAL**: `codigos/graficos/prisma_final.py` (HTML+CSS → Playwright,
  300 dpi). Cadena final: **814 → 493 → 445 → 48 → 27 no recuperados → 20 evaluados → 5 excluidos
  → 15 incluidos**, cuadrada por tramos en la verificación integral. El parcial de la fase 4 se
  conserva (`prisma_parcial_cribado.py`) y hay versión EN (`prisma_en.py`).
- **Figura 2A–2D** (año, país de la muestra, diseño, frecuencias C/R/O en 3 paneles):
  `codigos/graficos/figura_2_paneles_es.py` y `figura_2_paneles_en.py` (matplotlib, 300 dpi,
  datos leídos de la matriz de resultados, nunca a mano). Estilo de grises del programa.

## 7. Manuscrito

- `Manuscritos/` contiene las versiones ES y EN en HTML autocontenidos, generadas con pandoc
  desde los Word fuente (22 y 21 páginas en PDF de control). Estructura completa: resumen y
  abstract estructurados, 6 tablas + Figura 1 + Figura 2 (paneles) = 8 elementos.
- **24 referencias APA 7 verificadas una a una en Crossref** (DOI de Amagir et al. 2018
  corregido a 10.1177/2047173417719555; el heredado del Estudio 01 devolvía 404).

## 8. Cómo reproducir

1. Piloto de viabilidad (`codigos/busquedas/piloto_viabilidad.py`) y congelación del protocolo.
2. Ejecutar las búsquedas: Scopus/WoS/SciELO a mano (registrando cada corrida) y ERIC por API
   (`codigos/busquedas/eric_api.py`), con cada ejecución anotada en el registro de búsquedas.
3. Base maestra + deduplicación reforzada (`codigos/cribado/base_maestra_dedup.py`).
4. Geolocalizar y decidir el ámbito (`codigos/cribado/geolocalizacion.py`; aquí D02 = GLOBAL).
5. Cribado T/A formalizado (`codigos/cribado/cribado_titulo_abstract.py`), higiene de estados
   (`limpiar_estados.py`).
6. Recuperar textos completos (5 pasadas / 10 rutas), acta de no-recuperables con E8.
7. Extraer (matriz original 22 campos) y codificar (matriz de resultados por OE).
8. Generar tablas y figuras SOLO desde la matriz de resultados, y componer el manuscrito final.

Dependencias: Python 3 con `openpyxl`, `xlrd`, `matplotlib` y `playwright`. Las rutas internas de
los scripts apuntan a las carpetas del proyecto del momento en que se ejecutaron; ajústalas si lo
corres en otra máquina.

## 9. Límites declarados

- Revisor único con pre-clasificación por reglas y revisión manual; no se simulan dos
  revisores independientes.
- 27 de 48 textos no recuperables (E8 = 56 % del pool buscado): el corpus incluido puede sesgar
  hacia lo accesible en abierto; quedó declarado en las limitaciones del manuscrito.
- SciELO aporta 0 de los 15 incluidos (sus registros sin abstract dificultan el cribado T/A) —
  también declarado.
- País asignado según el texto del estudio (no por afiliación) y sin meta-análisis (D07):
  síntesis descriptiva por OE.
