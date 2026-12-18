#!/usr/bin/env python3
"""Diagrama PRISMA 2020 FINAL del estudio 02, con la fase 5 ya cerrada (17-dic-2026):
814 -> 493 -> 445 excluidos -> 48 buscados -> 27 no recuperados -> 20 evaluados -> 5 excluidos
-> 15 incluidos. La suma cuadra por tramos (verificada en la verificación integral del estudio).
Mismo método que los demás PRISMA del programa: HTML+CSS -> Playwright -> PNG 300 dpi.
"""
import os
from playwright.sync_api import sync_playwright

OUT = "/home/z/my-project/download/PROGRAMA_REVISIONES_SISTEMATICAS/INVESTIGACION_02_ALFABETIZACION_FINANCIERA_DIGITAL/04_SELECCION/F05_Diagrama_PRISMA_2020_FINAL.png"

HTML = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:'Helvetica Neue', Arial, sans-serif; background:#FFFFFF; color:#1F2937; padding:36px; width:1180px; }
  .titulo { font-size:24px; font-weight:700; text-align:center; margin-bottom:6px; }
  .subtitulo { font-size:14px; color:#64748B; text-align:center; margin-bottom:28px; }
  .marco { display:grid; grid-template-columns: 150px 1fr; column-gap:0; align-items:stretch; }
  .rail { display:flex; flex-direction:column; }
  .rail .fase { flex:1; display:flex; align-items:center; justify-content:center;
      border-right:3px solid #3A5C7A; color:#1E3050; font-weight:700; font-size:14px;
      letter-spacing:0.5px; text-transform:uppercase; padding:8px 10px 8px 4px; }
  .fase-1 { background:#F0F4F8; } .fase-2 { background:#E8EDF2; } .fase-3 { background:#E0E7EF; }
  .col-main { display:flex; flex-direction:column; }
  .caja { background:#EFF6FF; border:2px solid #3B82F6; border-radius:10px; padding:12px 16px;
      text-align:center; font-size:14.5px; line-height:1.45; width:560px; margin:0 auto; }
  .caja b { font-size:15.5px; }
  .caja.detalle { background:#F8FAFC; border:1px solid #94A3B8; font-size:12.5px; color:#334155;
      text-align:left; padding:8px 12px; width:520px; margin:6px auto 0 auto; }
  .caja.terminal { background:#F5F3FF; border-color:#7C3AED; }
  .excl { background:#FEF3C7; border:2px solid #D97706; border-radius:10px; padding:10px 14px;
      font-size:13px; line-height:1.5; width:430px; }
  .excl b { font-size:13.5px; }
  .fila { display:grid; grid-template-columns: 1fr 440px; column-gap:0; align-items:center; }
  .flecha-v { text-align:center; color:#64748B; font-size:20px; line-height:1.1; margin:4px 0; }
  .linea-h { border-top:2px dashed #94A3B8; width:30px; }
  .fila-ex { display:flex; align-items:center; }
  .pie { font-size:12px; color:#64748B; margin-top:20px; line-height:1.6; text-align:center; }
</style></head><body>
  <div class="titulo">Diagrama de flujo PRISMA 2020</div>
  <div class="subtitulo">Alfabetización financiera digital en adolescentes (2016–2026) · Ámbito global · Versión FINAL tras Fase 5 (17-dic-2026)</div>

  <div class="marco">
    <div class="rail">
      <div class="fase fase-1">Identificación</div>
      <div class="fase fase-2">Cribado</div>
      <div class="fase fase-3">Incluido</div>
    </div>
    <div class="col-main">

      <div class="fila">
        <div>
          <div class="caja"><b>Registros identificados en las bases consultadas (n = 814)</b></div>
          <div class="caja detalle">
            Scopus (n = 91) &nbsp;·&nbsp; Web of Science (n = 46) &nbsp;·&nbsp; ERIC vía API (n = 136) &nbsp;·&nbsp; SciELO es/pt/en (n = 541)<br>
            Ecuaciones amplia + específica por base; SciELO solo línea temática (desviación documentada, PRISMA-S)
          </div>
        </div>
        <div>
          <div class="fila-ex"><div class="linea-h"></div>
          <div class="excl"><b>Registros eliminados antes del cribado:</b><br>Duplicados exactos fusionados en dedup reforzada (n = 321) — DOI, título normalizado, pid SciELO</div></div>
        </div>
      </div>

      <div class="flecha-v">▼</div>

      <div class="fila">
        <div><div class="caja"><b>Registros únicos evaluados en el cribado (n = 493)</b></div></div>
      </div>

      <div class="flecha-v">▼</div>

      <div class="fila">
        <div>
          <div class="caja"><b>Registros excluidos tras el cribado título/abstract (n = 445)</b></div>
          <div class="caja detalle">
            E1_Fuera_de_tema (n = 344) · E2_Población_no_secundaria (n = 66) ·
            E6_Fecha_fuera_periodo (n = 21) · E4_Tipo_documento_no_apto (n = 11) ·
            E5_Idioma_no_incluido (n = 2) · E10_Articulo_retractado (n = 1)
          </div>
        </div>
      </div>

      <div class="flecha-v">▼</div>

      <div class="fila">
        <div>
          <div class="caja"><b>Reportes buscados para recuperación de texto completo (n = 48)</b><br>
          Potencialmente elegibles (30) + pendientes con condición (17) + antecedente separado por D06 (1)</div>
          <div class="caja detalle">Scopus 35 · WoS 4 · ERIC 6 · SciELO 3 — detalle en F04_Seleccion_titulo_abstract.xlsx (hoja Avanzan_48)</div>
        </div>
        <div>
          <div class="fila-ex"><div class="linea-h"></div>
          <div class="excl"><b>Antecedente gestionado aparte (OE0):</b><br>DF-0051 — revisión narrativa; alimenta el marco teórico, no cuenta como estudio primario</div></div>
        </div>
      </div>

      <div class="flecha-v">▼</div>

      <div class="fila">
        <div><div class="caja"><b>Reportes evaluados para elegibilidad a texto completo (n = 20)</b></div>
        <div class="caja detalle">21 PDFs recuperados en total (20 estudios primarios + 1 antecedente); descargas vía OA (Unpaywall/OpenAlex/repositorios/SciELO/Springer/Estudio 01)</div></div>
        <div>
          <div class="fila-ex"><div class="linea-h"></div>
          <div class="excl"><b>Reportes no recuperados (n = 27)</b><br>E8_Texto_no_recuperable: paywalls y bloqueos editoriales tras 5 pasadas de intentos (documentado registro a registro en el acta de descargas)</div></div>
        </div>
      </div>

      <div class="flecha-v">▼</div>

      <div class="fila">
        <div>
          <div class="caja terminal"><b>Estudios incluidos en la revisión (n = 15)</b><br>
          Corpus primario final — matriz de extracción en F06_Matriz_extraccion_original.xlsx</div>
        </div>
        <div>
          <div class="fila-ex"><div class="linea-h"></div>
          <div class="excl"><b>Reportes excluidos tras leer el texto completo (n = 5):</b><br>
          E1_Fuera_de_tema (n = 3: DF-0095, DF-0107, DF-0279 — sin componente digital en el texto) ·
          E2_Población_no_secundaria (n = 1: DF-0399 — nivel universitario) ·
          E5_Idioma_no_incluido (n = 1: DF-0032 — texto en húngaro)</div></div>
        </div>
      </div>

    </div>
  </div>

  <div class="pie">
    Ámbito geográfico: GLOBAL (sin criterio de exclusión por país; país de la muestra registrado como dato de caracterización, OE1).<br>
    Cribado con reglas secuenciales E10→E4→E6→E5→E1→E2 + bandera de tema + revisión manual de 210 registros ambiguos; regla conservadora: la duda avanza.
    Fase 5: evaluación de elegibilidad + extracción sobre los textos completos de los 20 reportes recuperados; los datos de abstract no se usaron como evidencia.<br>
    Fuentes: F03_Base_maestra.xlsx (493 únicos) · F05_Registro_descargas.xlsx · F05_Exclusiones_texto_completo.xlsx · F06_Matriz_extraccion_original.xlsx.
  </div>
</body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1180, "height": 900}, device_scale_factor=2)
    pg.set_content(HTML)
    pg.wait_for_timeout(400)
    pg.screenshot(path=OUT, full_page=True)
    b.close()
print("Guardado:", OUT, os.path.getsize(OUT), "bytes")
