#!/usr/bin/env python3
"""El mismo PRISMA FINAL pero en inglés (Figure 1), para el manuscrito EN.
Textos traducidos; las cifras NO se tocan (idénticas a la versión en español).
"""
import os
from playwright.sync_api import sync_playwright

OUT = "/home/z/my-project/download/PROGRAMA_REVISIONES_SISTEMATICAS/INVESTIGACION_02_ALFABETIZACION_FINANCIERA_DIGITAL/04_SELECCION/EN/Figura_1_PRISMA_2020_flow_diagram_FINAL.png"
os.makedirs(os.path.dirname(OUT), exist_ok=True)

HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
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
  <div class="titulo">PRISMA 2020 flow diagram</div>
  <div class="subtitulo">Digital financial literacy in adolescents (2016–2026) · Global scope · FINAL version after Phase 5 (Dec 17, 2026)</div>

  <div class="marco">
    <div class="rail">
      <div class="fase fase-1">Identification</div>
      <div class="fase fase-2">Screening</div>
      <div class="fase fase-3">Included</div>
    </div>
    <div class="col-main">

      <div class="fila">
        <div>
          <div class="caja"><b>Records identified in the databases searched (n = 814)</b></div>
          <div class="caja detalle">
            Scopus (n = 91) &nbsp;·&nbsp; Web of Science (n = 46) &nbsp;·&nbsp; ERIC via API (n = 136) &nbsp;·&nbsp; SciELO es/pt/en (n = 541)<br>
            Broad + specific equations per database; SciELO topical line only (documented deviation, PRISMA-S)
          </div>
        </div>
        <div>
          <div class="fila-ex"><div class="linea-h"></div>
          <div class="excl"><b>Records removed before screening:</b><br>Exact duplicates merged in enhanced deduplication (n = 321) — DOI, normalized title, SciELO pid</div></div>
        </div>
      </div>

      <div class="flecha-v">▼</div>

      <div class="fila">
        <div><div class="caja"><b>Unique records assessed for screening (n = 493)</b></div></div>
      </div>

      <div class="flecha-v">▼</div>

      <div class="fila">
        <div>
          <div class="caja"><b>Records excluded after title/abstract screening (n = 445)</b></div>
          <div class="caja detalle">
            E1_Off_topic (n = 344) · E2_Non-secondary_population (n = 66) ·
            E6_Date_outside_window (n = 21) · E4_Unsuitable_document_type (n = 11) ·
            E5_Language_not_included (n = 2) · E10_Retracted_article (n = 1)
          </div>
        </div>
      </div>

      <div class="flecha-v">▼</div>

      <div class="fila">
        <div>
          <div class="caja"><b>Reports sought for full-text retrieval (n = 48)</b><br>
          Potentially eligible (30) + pending with a condition (17) + background study separated by D06 (1)</div>
          <div class="caja detalle">Scopus 35 · WoS 4 · ERIC 6 · SciELO 3 — detail in F04_Seleccion_titulo_abstract.xlsx (Avanzan_48 sheet)</div>
        </div>
        <div>
          <div class="fila-ex"><div class="linea-h"></div>
          <div class="excl"><b>Background study handled separately (SO0):</b><br>DF-0051 — narrative review; feeds the theoretical framework, does not count as a primary study</div></div>
        </div>
      </div>

      <div class="flecha-v">▼</div>

      <div class="fila">
        <div><div class="caja"><b>Reports assessed for full-text eligibility (n = 20)</b></div>
        <div class="caja detalle">21 PDFs retrieved in total (20 primary studies + 1 background study); downloads via OA (Unpaywall/OpenAlex/repositories/SciELO/Springer/Study 01)</div></div>
        <div>
          <div class="fila-ex"><div class="linea-h"></div>
          <div class="excl"><b>Reports not retrieved (n = 27)</b><br>E8_Full_text_not_retrievable: paywalls and publisher blocks after 5 passes of attempts (logged entry by entry in the download record)</div></div>
        </div>
      </div>

      <div class="flecha-v">▼</div>

      <div class="fila">
        <div>
          <div class="caja terminal"><b>Studies included in the review (n = 15)</b><br>
          Final primary corpus — extraction matrix in F06_Matriz_extraccion_original.xlsx</div>
        </div>
        <div>
          <div class="fila-ex"><div class="linea-h"></div>
          <div class="excl"><b>Reports excluded after reading the full text (n = 5):</b><br>
          E1_Off_topic (n = 3: DF-0095, DF-0107, DF-0279 — no digital component in the text) ·
          E2_Non-secondary_population (n = 1: DF-0399 — university level) ·
          E5_Language_not_included (n = 1: DF-0032 — text in Hungarian)</div></div>
        </div>
      </div>

    </div>
  </div>

  <div class="pie">
    Geographic scope: GLOBAL (no country exclusion criterion; country of the sample recorded as a characterization variable, SO1).<br>
    Screening with sequential rules E10→E4→E6→E5→E1→E2 + topic flag + manual review of 210 ambiguous records; conservative rule: doubt advances.
    Phase 5: eligibility assessment + extraction on the full texts of the 20 retrieved reports; abstract data were not used as evidence.<br>
    Sources: F03_Base_maestra.xlsx (493 unique records) · F05_Registro_descargas.xlsx · F05_Exclusiones_texto_completo.xlsx · F06_Matriz_extraccion_original.xlsx.
  </div>
</body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1180, "height": 900}, device_scale_factor=2)
    pg.set_content(HTML)
    pg.wait_for_timeout(400)
    pg.screenshot(path=OUT, full_page=True)
    b.close()
print("Saved:", OUT, os.path.getsize(OUT), "bytes")
