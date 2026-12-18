#!/usr/bin/env python3
"""Enriquecimiento geográfico de los 493 únicos (para comparar
escenarios antes de decidir el ámbito: global vs América vs Iberoamérica vs América Latina).

Prioridad de fuentes de país: afiliaciones de Scopus/WoS (el país es el último segmento tras la
coma), luego OpenAlex por DOI —y por título para SciELO/ERIC sin DOI—, y como última opción el
dominio de la colección SciELO como proxy del país de la revista. Todo va quedando en un
checkpoint (est02_geo_ckpt.json) para poder cortar y retomar sin perder lo bajado.
Con el mailto entramos al "polite pool" de OpenAlex.

Al final compara cómo rendiría el cribado en cada escenario (Global 493->48 · América 285->13 ·
Iberoamérica 243->8 · América Latina 225->6); el ámbito quedó fijado en GLOBAL (decisión D02), así
que el cribado corrió sobre los 493 sin recorte geográfico.
"""
import csv, json, os, re, sys, time, threading, unicodedata, urllib.parse, urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import openpyxl, xlrd

R = "/home/z/my-project/download/PROGRAMA_REVISIONES_SISTEMATICAS/INVESTIGACION_02_ALFABETIZACION_FINANCIERA_DIGITAL"
IMP = f"{R}/03_BASE_BIBLIOGRAFICA/importaciones"
CKPT = "/home/z/my-project/scripts/est02_geo_ckpt.json"
OUT = f"{R}/03_BASE_BIBLIOGRAFICA/F03_geografia.json"
MAILTO = "revisiones.sistematicas@gmail.com"

# ----------------------------------------------------------------- utilidades
def norm_title(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return re.sub(r"\s+", " ", s)

def last_segment_country(text):
    """Devuelve candidatos país: último segmento tras coma de cada bloque."""
    out = []
    for block in re.split(r"[;.]", str(text or "")):
        block = block.strip()
        if not block:
            continue
        segs = [s.strip() for s in block.split(",") if s.strip()]
        if segs:
            out.append(segs[-1])
    return out

COUNTRY_NORM = {
    "united states": "United States", "usa": "United States", "u s a": "United States",
    "u s": "United States", "united states of america": "United States", "estados unidos": "United States",
    "united kingdom": "United Kingdom", "uk": "United Kingdom", "england": "United Kingdom",
    "scotland": "United Kingdom", "wales": "United Kingdom", "northern ireland": "United Kingdom",
    "great britain": "United Kingdom", "britain": "United Kingdom",
    "peoples r china": "China", "people s r china": "China", "p r china": "China", "prc": "China",
    "russia": "Russia", "russian federation": "Russia",
    "south korea": "South Korea", "republic of korea": "South Korea", "rep of korea": "South Korea",
    "korea": "South Korea", "north korea": "North Korea",
    "czech republic": "Czechia", "vietnam": "Vietnam", "viet nam": "Vietnam",
    "turkey": "Türkiye", "turkiye": "Türkiye", "iran": "Iran", "islamic republic of iran": "Iran",
    "netherlands": "Netherlands", "the netherlands": "Netherlands",
    "uae": "United Arab Emirates", "united arab emirates": "United Arab Emirates",
    "bosnia and herzegovina": "Bosnia and Herzegovina", "bosnia": "Bosnia and Herzegovina",
    "macedonia": "North Macedonia", "north macedonia": "North Macedonia",
    "dr congo": "DR Congo", "democratic republic of the congo": "DR Congo",
    "cote d ivoire": "Côte d'Ivoire", "ivory coast": "Côte d'Ivoire",
    "peru": "Peru", "perú": "Peru", "brasil": "Brazil", "brazil": "Brazil",
    "españa": "Spain", "spain": "Spain", "méxico": "Mexico", "mexico": "Mexico",
    "canada": "Canada", "canadá": "Canada", "colombia": "Colombia", "chile": "Chile",
    "argentina": "Argentina", "ecuador": "Ecuador", "uruguay": "Uruguay", "paraguay": "Paraguay",
    "bolivia": "Bolivia", "venezuela": "Venezuela", "cuba": "Cuba", "puerto rico": "Puerto Rico",
    "república dominicana": "Dominican Republic", "dominican republic": "Dominican Republic",
    "costa rica": "Costa Rica", "panama": "Panama", "panamá": "Panama", "guatemala": "Guatemala",
    "honduras": "Honduras", "el salvador": "El Salvador", "nicaragua": "Nicaragua",
    "haiti": "Haiti", "jamaica": "Jamaica", "trinidad and tobago": "Trinidad and Tobago",
    "south africa": "South Africa", "nigeria": "Nigeria", "kenya": "Kenya", "egypt": "Egypt",
    "ghana": "Ghana", "morocco": "Morocco", "indonesia": "Indonesia", "malaysia": "Malaysia",
    "india": "India", "philippines": "Philippines", "thailand": "Thailand", "pakistan": "Pakistan",
    "bangladesh": "Bangladesh", "sri lanka": "Sri Lanka", "nepal": "Nepal",
    "australia": "Australia", "new zealand": "New Zealand", "japan": "Japan",
    "germany": "Germany", "france": "France", "italy": "Italy", "portugal": "Portugal",
    "ireland": "Ireland", "austria": "Austria", "switzerland": "Switzerland", "poland": "Poland",
    "greece": "Greece", "sweden": "Sweden", "norway": "Norway", "denmark": "Denmark",
    "finland": "Finland", "belgium": "Belgium", "israel": "Israel", "saudi arabia": "Saudi Arabia",
    "qatar": "Qatar", "kuwait": "Kuwait", "oman": "Oman", "jordan": "Jordan", "lebanon": "Lebanon",
    "iraq": "Iraq", "yemen": "Yemen", "syria": "Syria", "taiwan": "Taiwan", "hong kong": "Hong Kong",
    "macao": "Macao", "macau": "Macao", "singapore": "Singapore", "china": "China",
    "romania": "Romania", "bulgaria": "Bulgaria", "hungary": "Hungary", "slovakia": "Slovakia",
    "slovenia": "Slovenia", "croatia": "Croatia", "serbia": "Serbia", "ukraine": "Ukraine",
    "lithuania": "Lithuania", "latvia": "Latvia", "estonia": "Estonia", "malta": "Malta",
    "cyprus": "Cyprus", "luxembourg": "Luxembourg", "iceland": "Iceland", "georgia": "Georgia",
    "armenia": "Armenia", "azerbaijan": "Azerbaijan", "kazakhstan": "Kazakhstan",
    "uzbekistan": "Uzbekistan", "mongolia": "Mongolia", "cambodia": "Cambodia", "laos": "Laos",
    "myanmar": "Myanmar", "brunei": "Brunei", "guinea": "Guinea", "tunisia": "Tunisia",
    "algeria": "Algeria", "libya": "Libya", "sudan": "Sudan", "ethiopia": "Ethiopia",
    "tanzania": "Tanzania", "uganda": "Uganda", "zambia": "Zambia", "zimbabwe": "Zimbabwe",
    "botswana": "Botswana", "namibia": "Namibia", "mozambique": "Mozambique", "angola": "Angola",
    "cameroon": "Cameroon", "senegal": "Senegal", "malawi": "Malawi", "rwanda": "Rwanda",
    "mauritius": "Mauritius", "fiji": "Fiji", "papua new guinea": "Papua New Guinea",
    "belarus": "Belarus", "moldova": "Moldova", "albania": "Albania",
}

def norm_country(name):
    s = unicodedata.normalize("NFKD", str(name or "")).strip()
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"\s+", " ", s).strip(" .")
    return COUNTRY_NORM.get(s)

# regiones (reusa regiones.json del programa)
REG = json.load(open("/home/z/my-project/scripts/regiones.json", encoding="utf-8"))
C2REGION = {c: r for r, cs in REG.items() for c in cs}
AMERICA_DEL_NORTE = REG["América del Norte"]
AMERICA_CENTRAL_CARIBE = REG["América Central y Caribe"]
AMERICA_DEL_SUR = REG["América del Sur"]
AMERICA = AMERICA_DEL_NORTE + AMERICA_CENTRAL_CARIBE + AMERICA_DEL_SUR
LATAM = AMERICA_DEL_SUR + AMERICA_CENTRAL_CARIBE + ["Mexico"]           # definición geográfica amplia
LATAM_LINGUISTICA = [c for c in LATAM if c not in {"Jamaica", "Trinidad and Tobago", "Barbados", "Bahamas", "Guyana", "Suriname", "Belize", "Puerto Rico"}]
IBERO = LATAM_LINGUISTICA + ["Spain", "Portugal"]

SCIELO_T2C = {
    "br": "Brazil", "es": "Spain", "pt": "Portugal", "cl": "Chile", "pe": "Peru",
    "mx": "Mexico", "co": "Colombia", "ve": "Venezuela", "cu": "Cuba", "cr": "Costa Rica",
    "uy": "Uruguay", "py": "Paraguay", "bo": "Bolivia", "ec": "Ecuador", "ar": "Argentina",
    "za": "South Africa", "sa": "South Africa", "do": "Dominican Republic", "hn": "Honduras",
    "ni": "Nicaragua", "pa": "Panama", "sv": "El Salvador", "gt": "Guatemala",
    "ma": "Morocco", "tn": "Tunisia", "dz": "Algeria", "ru": "Russia", "fr": "France",
    "pl": "Poland", "sk": "Slovakia", "lu": "Luxembourg", "is": "Iceland", "ie": "Ireland",
    "il": "Israel", "go": "South Africa",
}
SKIP_TOK = {"www", "scielo", "org", "com", "net", "gov", "edu", "php", "script"}

def scielo_domain_country(url):
    try:
        host = urllib.parse.urlparse(str(url or "").strip()).netloc.lower()
        toks = [t for t in host.split(".") if t and t not in SKIP_TOK]
        # caso especial ve.scielo.org / scielo.org.ve
        for t in toks:
            if t in SCIELO_T2C:
                return SCIELO_T2C[t]
    except Exception:
        pass
    return None

# ------------------------------------------------------- OpenAlex (con caché)
CK = json.load(open(CKPT, encoding="utf-8")) if os.path.exists(CKPT) else {}
_CK_LOCK = threading.RLock()
def save_ckpt():
    with _CK_LOCK:
        with open(CKPT, "w", encoding="utf-8") as f:
            json.dump(CK, f, ensure_ascii=False)

def oa_get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"revision-sistematica-est02 (mailto:{MAILTO})"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(12 * (i + 1)); continue
            if e.code == 404:
                return None
            time.sleep(3)
        except Exception:
            time.sleep(3)
    return None

def oa_by_doi(doi):
    key = f"doi::{doi}"
    with _CK_LOCK:
        if key in CK:
            return CK[key]
    d = oa_get(f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi)}?mailto={MAILTO}")
    time.sleep(0.15)
    with _CK_LOCK:
        CK[key] = d; save_ckpt()
    return d

def oa_by_title(title, year):
    """Resuelve el DOI vía Crossref (query.bibliographic) y devuelve el work OpenAlex."""
    doi_cr = crossref_resolve(title)
    if not doi_cr:
        return None
    return oa_by_doi(doi_cr)

_CR_LOCK = _CK_LOCK

def cr_get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"rev-est02/1.0 (mailto:{MAILTO})"})
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                time.sleep(8 * (i + 1)); continue
            if e.code == 404:
                return None
            time.sleep(2)
        except Exception:
            time.sleep(2)
    return None

def crossref_resolve(title):
    """DOI de Crossref por título con similitud >= 0.85 (caché en CK)."""
    key = f"cr::{norm_title(title)[:120]}"
    with _CK_LOCK:
        if key in CK:
            return CK[key]
    q = re.sub(r"[^\w\s]", " ", title).strip()
    url = ("https://api.crossref.org/works?query.bibliographic=" + urllib.parse.quote(q) +
           "&rows=3&select=DOI,title&mailto=" + MAILTO)
    res = cr_get(url)
    time.sleep(0.2)
    doi = None
    tN = norm_title(title)
    if res and res.get("message", {}).get("items"):
        best = 0.0
        for it in res["message"]["items"]:
            t2 = (it.get("title") or [""])[0]
            sim = difflib_ratio(tN, norm_title(t2))
            if sim > best and sim >= 0.85:
                best, doi = sim, str(it.get("DOI") or "").lower()
    with _CK_LOCK:
        CK[key] = doi; save_ckpt()
    return doi

def difflib_ratio(a, b):
    import difflib
    return difflib.SequenceMatcher(None, a, b).ratio()

def oa_countries(work):
    out, first_auth_country = [], None
    if not work:
        return out, first_auth_country
    authships = work.get("authorships") or []
    for i, a in enumerate(authships):
        for inst in (a.get("institutions") or []):
            cc = inst.get("country_code")
            name = inst.get("display_name") or ""
            if cc:
                cn = OA_ISO.get(cc, cc)
                out.append(cn)
                if i == 0 and first_auth_country is None:
                    first_auth_country = cn
    return out, first_auth_country

def oa_abstract(work):
    if not work:
        return ""
    inv = work.get("abstract_inverted_index")
    if not inv:
        return ""
    pos = {}
    for w, idxs in inv.items():
        for i in idxs:
            pos[i] = w
    return " ".join(pos[i] for i in sorted(pos))

# ------------------------------------------------------------ triage población
def triage(title, abstract, kw):
    txt = " ".join([title, abstract, kw]).lower()
    txt = unicodedata.normalize("NFKD", txt)
    txt = "".join(c for c in txt if not unicodedata.combining(c))
    ado = bool(re.search(r"adolescen|teen\b|teens\b|teenager|high[- ]school|secondary school|secondary education|"
                         r"school student|schoolchildren|middle school|junior high|senior high|k-?12|"
                         r"secundaria|bachillerato|preuniversitari|ensino m[eé]dio|ensino secund[áa]rio|"
                         r"estudantes? do ensino|m[eé]dio superior|escolar(es)?\b", txt))
    uni = bool(re.search(r"university student|college student|undergraduate|graduate student|"
                         r"higher education|tertiary education|universit[áa]rio|universitari|"
                         r"educaci[oó]n superior|estudiantes universitarios|docentes universitarios|"
                         r"faculty", txt))
    adult = bool(re.search(r"\badult(s)?\b|employees?\b|worker(s)?\b|workers\b|sme|smes|entrepreneur|"
                           r"investors?\b|consumers?\b|household(s)?\b|working adults|millennials|"
                           r"financial advisors?\b|bank customers?\b", txt))
    child = bool(re.search(r"\bchild(ren)?\b|primary school|elementary school|primaria|ensino fundamental|"
                           r"\bnin(o|os|a|as)\b|kids\b", txt))
    return ado, uni, adult, child

# ----------------------------------------------------------------- 1. cargar
wb = openpyxl.load_workbook(f"{R}/03_BASE_BIBLIOGRAFICA/F03_Base_maestra.xlsx", read_only=True)
ws = wb["Base_maestra"]
rows = list(ws.iter_rows(values_only=True))
hdr_i = next(i for i, r in enumerate(rows) if r[1] == "ID")
hdr = {h: i for i, h in enumerate(rows[hdr_i]) if h}
data = []
for r in rows[hdr_i + 1:]:
    if not r[hdr["ID"]]:
        continue
    data.append({
        "id": str(r[hdr["ID"]]).strip(),
        "titulo": str(r[hdr["Título"]] or "").strip(),
        "tit_n": str(r[hdr["Titulo_normalizado"]] or "").strip(),
        "doi_n": str(r[hdr["DOI_normalizado"]] or "").strip(),
        "base": str(r[hdr["Base_de_procedencia"]] or "").strip(),
        "estado_dup": str(r[hdr["Estado_duplicado"]] or "").strip(),
        "anio": r[hdr["Año"]],
        "tipo": str(r[hdr["Tipo_de_documento"]] or "").strip(),
        "idioma": str(r[hdr["Idioma"]] or "").strip(),
        "url": str(r[hdr["URL"]] or "").strip(),
        "kw": str(r[hdr["Palabras_clave"]] or "").strip(),
        "abstract": str(r[hdr["Abstract"]] or "").strip(),
    })
unicos = [d for d in data if d["estado_dup"] == "Único"]
print(f"Total filas: {len(data)} · únicos: {len(unicos)}", flush=True)

# ------------------------------------------- 2. países desde Scopus y WoS
pais_por_doi, pais_por_tit = defaultdict(set), defaultdict(set)
pais_scopus_contacto = {}   # doi/tit -> país de contacto (prioridad principal)

def add_countries(doi, tit, cset, contacto=None):
    if doi:
        pais_por_doi[doi] |= cset
    if tit:
        pais_por_tit[tit] |= cset
        if contacto:
            pais_scopus_contacto.setdefault(tit, contacto)

for fn, variante in [("scopus/F03_import_Scopus_amplia_2026-12-16.csv", "amplia"),
                     ("scopus/F03_import_Scopus_especifica_2026-12-16.csv", "especifica")]:
    with open(f"{IMP}/{fn}", encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            cs = {c for c in map(norm_country, last_segment_country(x.get("Affiliations"))) if c}
            contacto = None
            cc = map(norm_country, last_segment_country(x.get("Correspondence Address")))
            cc = [c for c in cc if c]
            if cc:
                contacto = cc[0]
                cs.add(contacto)
            doi, tit = str(x.get("DOI") or "").strip().lower().rstrip(" .,"), norm_title(x.get("Title"))
            if cs:
                add_countries(doi, tit, cs, contacto)

for fn in ["wos/F03_import_WOS_amplia_2026-12-16.xls", "wos/F03_import_WOS_especifico_2026-12-16.xls",
           "wos/F03_import_WOS_especifico_2_2026-12-16.xls", "wos/F03_import_WOS_especifico_3_2026-12-16.xls"]:
    p = f"{IMP}/{fn}"
    if not os.path.exists(p):
        continue
    sh = xlrd.open_workbook(p).sheet_by_index(0)
    hdrw = [str(sh.cell_value(0, c)).strip() for c in range(sh.ncols)]
    for r_ in range(1, sh.nrows):
        x = dict(zip(hdrw, [sh.cell_value(r_, c) for c in range(sh.ncols)]))
        cs = set()
        for campo in ["Addresses", "Reprint Addresses"]:
            cs |= {c for c in map(norm_country, last_segment_country(x.get(campo))) if c}
        contacto = None
        cc = [c for c in map(norm_country, last_segment_country(x.get("Reprint Addresses"))) if c]
        if cc:
            contacto = cc[0]
        doi, tit = str(x.get("DOI") or "").strip().lower().rstrip(" .,"), norm_title(x.get("Article Title"))
        if cs:
            add_countries(doi, tit, cs, contacto)

# --------------------------------------------------- 3. OpenAlex por registro
OA_ISO = {"US": "United States", "GB": "United Kingdom", "CN": "China", "RU": "Russia",
          "KR": "South Korea", "KP": "North Korea", "VN": "Vietnam", "TR": "Türkiye", "IR": "Iran",
          "TW": "Taiwan", "HK": "Hong Kong", "MO": "Macao", "CZ": "Czechia", "AE": "United Arab Emirates",
          "CD": "DR Congo", "CI": "Côte d'Ivoire", "GB-ENG": "United Kingdom",
          "GB-SCT": "United Kingdom", "GB-WLS": "United Kingdom", "GB-NIR": "United Kingdom",
          "PE": "Peru", "BR": "Brazil", "CL": "Chile", "MX": "Mexico", "CO": "Colombia",
          "VE": "Venezuela", "CU": "Cuba", "CR": "Costa Rica", "UY": "Uruguay", "PY": "Paraguay",
          "BO": "Bolivia", "EC": "Ecuador", "AR": "Argentina", "ES": "Spain", "PT": "Portugal",
          "FR": "France", "DE": "Germany", "IT": "Italy", "NL": "Netherlands", "BE": "Belgium",
          "SE": "Sweden", "NO": "Norway", "DK": "Denmark", "FI": "Finland", "AT": "Austria",
          "CH": "Switzerland", "PL": "Poland", "GR": "Greece", "RO": "Romania", "BG": "Bulgaria",
          "HU": "Hungary", "SK": "Slovakia", "SI": "Slovenia", "HR": "Croatia", "RS": "Serbia",
          "UA": "Ukraine", "EE": "Estonia", "LV": "Latvia", "LT": "Lithuania", "CY": "Cyprus",
          "MT": "Malta", "LU": "Luxembourg", "IS": "Iceland", "IE": "Ireland", "IL": "Israel",
          "SA": "Saudi Arabia", "QA": "Qatar", "KW": "Kuwait", "JO": "Jordan", "LB": "Lebanon",
          "EG": "Egypt", "MA": "Morocco", "TN": "Tunisia", "DZ": "Algeria", "NG": "Nigeria",
          "GH": "Ghana", "KE": "Kenya", "ZA": "South Africa", "TZ": "Tanzania", "UG": "Uganda",
          "ET": "Ethiopia", "ZM": "Zambia", "ZW": "Zimbabwe", "BW": "Botswana", "NA": "Namibia",
          "MZ": "Mozambique", "RW": "Rwanda", "CM": "Cameroon", "SN": "Senegal", "MU": "Mauritius",
          "IN": "India", "PK": "Pakistan", "BD": "Bangladesh", "LK": "Sri Lanka", "NP": "Nepal",
          "KZ": "Kazakhstan", "UZ": "Uzbekistan", "MN": "Mongolia", "KH": "Cambodia", "LA": "Laos",
          "MM": "Myanmar", "BN": "Brunei", "TH": "Thailand", "PH": "Philippines", "ID": "Indonesia",
          "MY": "Malaysia", "SG": "Singapore", "JP": "Japan", "AU": "Australia", "NZ": "New Zealand",
          "FJ": "Fiji", "PG": "Papua New Guinea", "CA": "Canada", "PA": "Panama", "GT": "Guatemala",
          "HN": "Honduras", "SV": "El Salvador", "NI": "Nicaragua", "DO": "Dominican Republic",
          "PR": "Puerto Rico", "HT": "Haiti", "JM": "Jamaica", "TT": "Trinidad and Tobago",
          "BB": "Barbados", "BS": "Bahamas", "GY": "Guyana", "SR": "Suriname", "BZ": "Belize",
          "BY": "Belarus", "MD": "Moldova", "AL": "Albania", "BA": "Bosnia and Herzegovina",
          "MK": "North Macedonia", "GE": "Georgia", "AM": "Armenia", "AZ": "Azerbaijan",
          "IQ": "Iraq", "YE": "Yemen", "SY": "Syria", "OM": "Oman", "GE2": "Georgia",
          "MV": "Maldives", "BT": "Bhutan", "AF": "Afghanistan", "LY": "Libya", "SD": "Sudan",
          "ML": "Mali", "BF": "Burkina Faso", "NE": "Niger", "TD": "Chad", "GM": "Gambia",
          "GN": "Guinea", "LR": "Liberia", "SL": "Sierra Leone", "TG": "Togo", "BJ": "Benin",
          "GA": "Gabon", "CG": "Congo", "CF": "Central African Republic", "SO": "Somalia",
          "MG": "Madagascar", "KM": "Comoros", "MW": "Malawi", "LS": "Lesotho", "SZ": "Eswatini",
          "BI": "Burundi", "DJ": "Djibouti", "ER": "Eritrea", "SS": "South Sudan"}
OA_ISOLAT = {}

need_oa = []
for d in unicos:
    tiene = (pais_por_doi.get(d["doi_n"]) or pais_por_tit.get(d["tit_n"]) or set())
    if d["base"] == "SciELO":
        need_oa.append(d)      # país real de autores + abstract (la colección es solo proxy)
    elif d["base"] == "ERIC":
        need_oa.append(d)      # ERIC no da país
    elif not tiene:
        need_oa.append(d)
print(f"Registros que requieren enriquecimiento: {len(need_oa)}")

def enriquecer(d):
    if d["doi_n"]:
        d["doi_cr"] = d["doi_n"]
        w = oa_by_doi(d["doi_n"])
    else:
        d["doi_cr"] = crossref_resolve(d["titulo"])
        w = oa_by_doi(d["doi_cr"]) if d["doi_cr"] else None
    cs, first_c = oa_countries(w)
    cs = {OA_ISO.get(c, c) for c in cs}
    if cs:
        add_countries(d["doi_n"], d["tit_n"], cs, first_c)
    if not d["abstract"]:
        ab = oa_abstract(w)
        if ab and len(ab) > 80:
            d["abstract_oa"] = ab
    return d

with ThreadPoolExecutor(max_workers=4) as ex:
    for i, d in enumerate(ex.map(enriquecer, need_oa)):
        if (i + 1) % 40 == 0:
            print(f"  enriquecidos {i+1}/{len(need_oa)}", flush=True); save_ckpt()
save_ckpt()
print("Enriquecimiento OpenAlex terminado.", flush=True)

# ------------------------------------------------- 4. clasificación por ID
res = {}
for d in unicos:
    cset = set(pais_por_doi.get(d["doi_n"], set())) | set(pais_por_tit.get(d["tit_n"], set()))
    contacto = pais_scopus_contacto.get(d["tit_n"]) if d["base"] == "Scopus" else None
    proxy_scielo = scielo_domain_country(d["url"]) if d["base"] == "SciELO" else None
    if d["base"] == "SciELO" and proxy_scielo and not cset:
        cset = {proxy_scielo}
    principal = None; fuente_princ = "sin_dato"
    # prioridad: contacto Scopus -> OpenAlex 1er autor (ya mezclado) -> primer país de la lista -> proxy SciELO
    if contacto:
        principal, fuente_princ = contacto, "Scopus (autor de correspondencia)"
    elif cset:
        principal, fuente_princ = sorted(cset)[0], "afiliaciones"
    if proxy_scielo and fuente_princ == "sin_dato":
        principal, fuente_princ = proxy_scielo, "proxy colección SciELO"
    if d["base"] == "SciELO" and proxy_scielo and fuente_princ.startswith("afiliaciones"):
        fuente_princ += " (+" + proxy_scielo + " colección)"
    reg = C2REGION.get(principal, "Sin dato" if not principal else "Otro")
    ado, uni, adult, child = triage(d["titulo"], d["abstract"] or d.get("abstract_oa", ""), d["kw"])
    res[d["id"]] = {
        "titulo": d["titulo"], "anio": d["anio"], "base": d["base"], "doi": d["doi_n"],
        "doi_enriquecido": d.get("doi_cr", ""),
        "paises": sorted(cset), "pais_principal": principal, "fuente_pais": fuente_princ,
        "region": reg, "proxy_scielo": proxy_scielo,
        "abstract_enr": (d["abstract"] or d.get("abstract_oa", "")),
        "abstract_len": len(d["abstract"] or "") or len(d.get("abstract_oa", "")),
        "tri_ado": ado, "tri_uni": uni, "tri_adult": adult, "tri_child": child,
        "tipo": d["tipo"], "idioma": d["idioma"],
    }

# ----------------------------------------------------------- 5. escenarios
def count(scope_set, field="paises", strict=False):
    n = 0
    for d in unicos:
        r = res[d["id"]]
        paises = r["paises"]
        if strict:
            ok = r["pais_principal"] in scope_set
        else:
            ok = any(p in scope_set for p in paises)
        n += ok
    return n

def survivors(scope_set):
    """Estimación del post-cribado: ado y no uni/adult-only; sin abstract cuenta 'a revisar'."""
    inc, rev, exc = [], [], []
    for d in unicos:
        r = res[d["id"]]
        if not any(p in scope_set for p in r["paises"]):
            continue
        if r["tri_ado"] and not r["tri_uni"]:
            inc.append(d["id"])
        elif (not r["tri_ado"]) and (r["tri_uni"] or r["tri_adult"]):
            exc.append(d["id"])
        else:
            rev.append(d["id"])
    return inc, rev, exc

todos_los_paises = set(C2REGION.keys())
for d in unicos:
    todos_los_paises |= set(res[d["id"]]["paises"])
escenarios = {
    "GLOBAL": todos_los_paises,
    "AMERICA": set(AMERICA),
    "LATAM": set(LATAM),
    "LATAM_linguistica": set(LATAM_LINGUISTICA),
    "IBEROAMERICA": set(IBERO),
}
print("\n===== ESCENARIOS (cualquier afiliación en el ámbito / país principal en el ámbito) =====")
for k, sset in escenarios.items():
    n_any = count(sset)
    n_prin = count(sset, strict=True)
    print(f"{k:20s} principal={n_prin:4d}  cualquiera={n_any:4d}")

print("\n===== ESTIMACIÓN de supervivientes tras cribado (adolescente sí / universitario-adulto no) =====")
for k, sset in escenarios.items():
    inc, rev, exc = survivors(sset)
    print(f"{k:20s} incluir≈{len(inc):3d}  revisar≈{len(rev):3d}  excluir≈{len(exc):3d}")

# ----------------------------------------------------------- 6. tablas detalle
print("\n===== PAÍSES (América) — país principal =====")
c_am = Counter()
for d in unicos:
    r = res[d["id"]]
    if r["pais_principal"] in set(AMERICA):
        c_am[r["pais_principal"]] += 1
for c, n in c_am.most_common():
    print(f"  {c:28s} {n}")

print("\n===== PAÍSES (fuera de América) — país principal, top 25 =====")
c_no = Counter()
for d in unicos:
    r = res[d["id"]]
    p = r["pais_principal"]
    if p and p not in set(AMERICA):
        c_no[p] += 1
for c, n in c_no.most_common(25):
    print(f"  {c:28s} {n}")

sd = sum(1 for d in unicos if not res[d["id"]]["pais_principal"])
print(f"\nSin país identificable: {sd}")

# triage global
ta = sum(1 for d in unicos if res[d["id"]]["tri_ado"])
tu = sum(1 for d in unicos if res[d["id"]]["tri_uni"])
tA = sum(1 for d in unicos if res[d["id"]]["tri_adult"])
print(f"Triage global: señal adolescente={ta} · señal universitaria={tu} · señal adulto={tA}")

json.dump({"fecha": time.strftime("%Y-%m-%d"), "escenarios_def": {k: sorted(v) for k, v in escenarios.items()},
           "registros": res}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"\nGuardado: {OUT}")
