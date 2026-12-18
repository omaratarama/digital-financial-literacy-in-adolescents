# Código del Estudio 02 — búsquedas, cribado y gráficos

Aquí están los scripts que se usaron en el proceso de la revisión, separados de todo lo demás.
No hay nada de construcción de texto del manuscrito: solo las búsquedas, el cribado y los
gráficos. Los archivos están tal cual se ejecutaron en diciembre de 2026; las rutas internas
apuntan a las carpetas del proyecto de esa fecha, así que si se corre en otra máquina hay que
ajustar la carpeta raíz de cada script.

## busquedas/
- `piloto_viabilidad.py` — conteos reales en OpenAlex y ERIC antes de congelar el protocolo
  (2026-12-16). De aquí salió la decisión de que la ecuación amplia lleve EF general + contexto
  digital, porque el término central "digital financial literacy" por sí solo recupera muy poco.
- `eric_api.py` — ejecución FORMAL de ERIC por el API oficial: 3 consultas (descriptores 127,
  amplia 9, específica 1 como control), descarga por lotes de 200 con pausa, y cada JSON guarda
  query + URL + numFound + fecha.

## cribado/
- `deduplicacion_reforzada.py` — herramienta del programa para señalar duplicados por DOI exacto,
  título normalizado y versiones lingüísticas. En este estudio la deduplicación corrió integrada
  en el pipeline de la fase 3; el script queda como chequeo independiente.
- `base_maestra_dedup.py` — fase 3 completa: lee las 9 importaciones, deduplica (union-find por
  DOI, título normalizado y pid SciELO + segunda pasada L2 por abstract casi idéntico), coloca
  las banderas E4/E5/E6/E10 y congela los valores de la fase. Resultado: 814 -> 493 únicos.
- `geolocalizacion.py` — país/región de los 493 por afiliaciones (Scopus/WoS), OpenAlex por DOI o
  título, y colección SciELO como última opción, con checkpoint para poder interrumpir. Al final
  compara escenarios (global / América / Iberoamérica / América Latina); se eligió GLOBAL (D02).
- `cribado_titulo_abstract.py` — formaliza el cribado de los 493 en la base maestra con motivo
  único en orden secuencial (E10 > E4 > E6 > E5 > E1 > E2). Regla conservadora: la duda avanza.
  Resultado: 445 excluidos, 48 avanzan.
- `limpiar_estados.py` — higiene de estados: los 321 duplicados exactos pasan a "Duplicado
  (retirado antes del cribado)" y se re-verifican los conteos.

## graficos/
- `prisma_parcial_cribado.py` — PRISMA parcial de la fase 4: 814 -> 493 -> 445 -> 48
  (HTML + Playwright, 300 dpi).
- `prisma_final.py` — PRISMA FINAL de la revisión: 814 -> 493 -> 445 -> 48 -> 27 no recuperados
  -> 20 evaluados -> 5 excluidos -> 15 incluidos.
- `prisma_en.py` — el mismo PRISMA FINAL en inglés (Figure 1) para el manuscrito EN.
- `figura_2_paneles_es.py` — Figura 2 A-D en español: año, país de la muestra, diseño y
  frecuencias de códigos C/R/O. Datos de est02_f07_datos.json, que sale de la matriz de
  resultados (regla del programa: las figuras se generan SOLO desde esa matriz).
- `figura_2_paneles_en.py` — Figure 2 A-D en inglés, mismos datos con diccionarios fijos de
  traducción.

## Dependencias
Python 3 con `openpyxl`, `xlrd` (los .xls de WoS), `matplotlib` y `playwright` (navegador
chromium instalado con `playwright install chromium`). Fuentes de matplotlib: Noto Sans SC +
DejaVu Sans.

## Notas
- Las cifras PRISMA van congeladas dentro de los scripts de gráficos a propósito: son las del
  manuscrito, no un cálculo al vuelo.
- El resto del pipeline (recuperación de PDFs en 5 pasadas, matrices F06, tablas de la fase 7,
  manuscrito y su versión EN) no entra aquí porque no es cribado ni gráficos.
