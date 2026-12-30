"""Extrae el programa de Izquierda Unida para las elecciones generales del 22 de junio de 1986.

Estructura del PDF (58 páginas, Microsoft Word / Acrobat PDFWriter 4.0, TimesNewRoman 11 pt):
- Página 1: portada («EL COMPROMISO DE IZQUIERDA UNIDA CON LA SOCIEDAD ESPAÑOLA»).
- Páginas 2-4: índice general.
- Páginas 5-10: «PREAMBULO PARA ESPAÑOLAS Y ESPAÑOLES».
- Páginas 11-58: 16 capítulos en números romanos (I..XVI), encabezados en TimesNewRoman 13,9 pt
  color #993300.
  - Capítulos II, IV, VII, XII y XVI: sin apartados numerados; propuestas en viñetas «•» (Symbol 11 pt,
    texto en x ≈ 103) más párrafos finales con propuesta explícita (IV, VII, XVI).
  - Capítulos V, VIII, IX, X, XIII, XIV y XV: apartados numerados «1. …»; propuestas en viñetas «•»
    (y párrafos numerados 1..3 en VIII.3, más propuesta final en XIV.6 y texto del epígrafe XV.6).
  - Capítulo I: seis apartados numerados en prosa; cada párrafo con propuesta de IU es una medida.
  - Capítulo III: mezcla epígrafes con letras («a) … j)» en III.1, con subviñetas en «b)») y
    subapartados («a) …» en III.3, III.4 y III.5) con viñetas «•».
  - Capítulo VI: diez medidas numeradas «1. … 10.» con título en negrita y desarrollo en prosa.
  - Capítulo XI: apartados 1, 2 y 3 con propuestas con letra («a) …»), apartado 4 en prosa y
    apartado 5 con viñetas «•».
  - Pies de página: número de página en CalistoMT 12 pt (y ≥ 780).

Uso: python scripts/extract_iu_1986.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
from __future__ import annotations

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias  # noqa: E402

import fitz  # noqa: E402

PAGINAS = 58
PRIMERA_PAGINA = 11
TOTAL_MEDIDAS = 343
FUENTE_PDF = "https://izquierdaunida.org/descargar-adjunto/24sWi8HRWXyRnigTbQxpmQ,,"

BLOQUE_CATEGORIA_BASE = {
    1: "exterior",
    2: "defensa",
    3: "empleo",
    4: "energia",
    5: "energia",
    6: "innovacion",
    7: "sanidad",
    8: "democracia",
    9: "democracia",
    10: "administracion",
    11: "justicia",
    12: "identidad",
    13: "educacion",
    14: "social",
    15: "social",
    16: "democracia",
}

CATEGORIA_MEDIDA: dict[int, str] = {
    # III.1 Reformas de estructura
    20: "fiscalidad",
    **{n: "rural" for n in range(21, 31)},
    31: "innovacion",
    32: "social",
    33: "innovacion",
    34: "energia",
    36: "innovacion",
    37: "infraestructuras",
    # III.2 Política de empleo (inversión pública y reindustrialización)
    38: "administracion",
    39: "administracion",
    40: "administracion",
    41: "innovacion",
    # III.3 Solidaridad (fiscal, precios, pensiones, vivienda)
    **{n: "fiscalidad" for n in range(46, 53)},
    53: "territorio",
    54: "territorio",
    55: "innovacion",
    56: "innovacion",
    **{n: "social" for n in range(62, 67)},
    67: "vivienda",
    68: "vivienda",
    69: "vivienda",
    # III.4 Participación
    73: "democracia",
    74: "democracia",
    # III.5 Emigración
    87: "educacion",
    88: "exterior",
    89: "exterior",
    90: "fiscalidad",
    **{n: "exterior" for n in range(91, 96)},
    96: "inmigracion",
    # V Ecología
    **{n: "rural" for n in range(121, 129)},
    132: "infraestructuras",
    133: "vivienda",
    134: "vivienda",
    135: "educacion",
    136: "democracia",
    # VI Ciencia y tecnología
    138: "territorio",
    141: "educacion",
    146: "exterior",
    # VII Salud y servicios sociales
    155: "social",
    # VIII Democratización del Estado
    **{n: "territorio" for n in range(163, 172)},
    # IX Participación y movilización social
    **{n: "empleo" for n in range(173, 176)},
    **{n: "rural" for n in range(183, 187)},
    **{n: "empleo" for n in range(187, 191)},
    # XI Libertades públicas, seguridad ciudadana y justicia
    215: "inmigracion",
    216: "inmigracion",
    218: "democracia",
    **{n: "seguridad" for n in range(219, 232)},
    241: "inmigracion",
    242: "defensa",
    243: "defensa",
    244: "seguridad",
    245: "familia",
    246: "social",
    247: "sanidad",
    # XII Cultura
    254: "democracia",
    264: "justicia",
    # XIV Liberación de las mujeres
    284: "sanidad",
    285: "sanidad",
    286: "social",
    287: "familia",
    288: "familia",
    289: "familia",
    290: "sanidad",
    291: "sanidad",
    292: "familia",
    **{n: "empleo" for n in range(293, 299)},
    299: "fiscalidad",
    300: "empleo",
    301: "empleo",
    302: "empleo",
    303: "administracion",
    304: "social",
    **{n: "educacion" for n in range(305, 310)},
    310: "identidad",
    311: "identidad",
    **{n: "seguridad" for n in range(312, 317)},
    317: "social",
    318: "administracion",
    # XV Juventud
    319: "administracion",
    320: "justicia",
    321: "defensa",
    322: "educacion",
    323: "educacion",
    **{n: "empleo" for n in range(324, 330)},
    330: "sanidad",
    331: "sanidad",
    332: "justicia",
    333: "democracia",
    334: "identidad",
    335: "social",
    336: "familia",
    # XVI Medios de comunicación
    342: "identidad",
}

CIFRAS_PROGRAMA: list[dict] = [
    {"valor": "0,7 %", "unidad": "del PIB", "texto": "ayuda oficial al desarrollo para los países menos avanzados", "contexto": "una contribución del 0,7% del Producto Interior Bruto", "medida": 7},
    {"valor": "2 años", "unidad": "en la Universidad", "texto": "fase común de formación humanística para futuros oficiales de los tres ejércitos", "contexto": "por un período de dos años", "medida": 14},
    {"valor": "20 años", "unidad": "de prohibición", "texto": "prohibición de vender madera y tierra en terrenos quemados", "contexto": "durante veinte años en los terrenos quemados", "medida": 29},
    {"valor": "2 %", "unidad": "del PIB", "texto": "inversión en política científica y tecnológica", "contexto": "con la inversión del 2% del PIB", "medida": 33},
    {"valor": "35 horas", "unidad": "semanales", "texto": "objetivo de jornada laboral (con ley inmediata de 38 horas)", "contexto": "reducción de la jornada laboral a 35 horas semanales", "medida": 42},
    {"valor": "1 %", "unidad": "anual", "texto": "ritmo de reducción del IPC respecto al año anterior", "contexto": "al ritmo de un 1% anual", "medida": 55},
    {"valor": "50.000 pts", "unidad": "salario mínimo", "texto": "incremento inmediato del salario mínimo interprofesional", "contexto": "salario mínimo interprofesional a 50.000 pts", "medida": 58},
    {"valor": "60 %", "unidad": "cobertura mínima", "texto": "tasa de protección al desempleo (frente al 30 % vigente)", "contexto": "al menos al 60%", "medida": 59},
    {"valor": "40 %", "unidad": "de descuento", "texto": "descuento en tarifas de transporte a España para emigrantes en ultramar", "contexto": "el 40% de descuento en las tarifas", "medida": 88},
    {"valor": "6.000.000 kW", "unidad": "hidroeléctricos", "texto": "potencial hidroeléctrico instalable en embalses existentes", "contexto": "en 6.000.000 de KW", "medida": 101},
    {"valor": "1,5 %", "unidad": "del PIB", "texto": "recursos destinados a I+D al final de la legislatura (recomendación de la OCDE)", "contexto": "se alcance en torno al 1,5%", "medida": 139},
    {"valor": "50.000", "unidad": "profesores y ayudantes", "texto": "plantilla universitaria acorde con las funciones docentes e investigadoras", "contexto": "unos 50.000 profesores y ayudantes", "medida": 141},
    {"valor": "6,5 %", "unidad": "del PIB", "texto": "gasto sanitario público (incremento de dos puntos del PIB)", "contexto": "llegar al 6,5% del PIB", "medida": 147},
    {"valor": "400", "unidad": "diputados", "texto": "ampliación del Congreso desde 350 escaños hasta el techo constitucional", "contexto": "de 350 a 400", "medida": 159},
    {"valor": "15 %", "unidad": "de los PGE", "texto": "participación de los Ayuntamientos en los Presupuestos Generales en 1987", "contexto": "en 1987 al 15%", "medida": 168},
    {"valor": "70 %", "unidad": "tope en tarifa", "texto": "límite del coste del transporte de viajeros repercutido en la tarifa", "contexto": "por encima del 70%", "medida": 170},
    {"valor": "5 %", "unidad": "del censo", "texto": "firmas necesarias para proponer un referéndum municipal", "contexto": "con el 5% de firmas del censo electoral", "medida": 182},
    {"valor": "300.000", "unidad": "puestos escolares", "texto": "sustitución de puestos escolares públicos de EGB en mal estado", "contexto": "Sustitución de 300.000 puestos escolares públicos", "medida": 267},
    {"valor": "15 %", "unidad": "base inicial", "texto": "mínimo de mujeres en altos cargos de la Administración y empresas públicas", "contexto": "15%, como base inicial, de mujeres", "medida": 303},
    {"valor": "64 años", "unidad": "edad de pensión", "texto": "derecho a pensión por trabajo en el hogar si no se percibe otra", "contexto": "con derecho a pensión a los 64 años", "medida": 304},
]

PLAZOS_PROGRAMA: list[dict] = [
    {"plazo": "Inmediata", "texto": "Salida de España del Comité Militar de la OTAN y del grupo de planes nucleares", "medida": 1},
    {"plazo": "Inmediata", "texto": "Promulgación de la nueva Ley de Cooperativas", "medida": 35},
    {"plazo": "Inmediata", "texto": "Promulgación de una Ley de 38 horas semanales", "medida": 42},
    {"plazo": "Inmediata", "texto": "Incremento del salario mínimo interprofesional a 50.000 pesetas", "medida": 58},
    {"plazo": "Inmediata", "texto": "Medidas de control y eliminación de la contaminación en centrales térmicas", "medida": 107},
    {"plazo": "Inmediata", "texto": "Paralización de las centrales nucleares con irregularidades en su funcionamiento", "medida": 109},
    {"plazo": "Inmediata", "texto": "Protección de los espacios naturales gravemente amenazados", "medida": 117},
    {"plazo": "Inmediata", "texto": "Puesta en marcha del Inventario del Patrimonio Cultural", "medida": 260},
    {"plazo": "Inmediata", "texto": "Acceso público a todos los trabajos del Centro de Investigaciones Sociológicas", "medida": 343},
    {"plazo": "En 1987", "texto": "Participación de los Ayuntamientos del 15 % en los Presupuestos Generales del Estado", "medida": 168},
    {"plazo": "Antes de las elecciones de 1987", "texto": "Presentación de un Proyecto de Ley General de la Autonomía Local", "medida": 171},
    {"plazo": "A más tardar en 1988", "texto": "Salida de los efectivos militares norteamericanos de las bases en España", "medida": 3},
    {"plazo": "Al final de la legislatura", "texto": "Alcanzar en torno al 1,5 % del PIB para investigación y desarrollo", "medida": 139},
    {"plazo": "Al final de la legislatura", "texto": "Adscripción de todos los ciudadanos a un centro de salud de atención primaria", "medida": 149},
]

ORDEN_PLAZOS: list[str] = [
    "Inmediata",
    "En 1987",
    "Antes de las elecciones de 1987",
    "A más tardar en 1988",
    "Al final de la legislatura",
]

DEROGA_MAP: dict[int, str] = {
    62: "Ley de Pensionistas",
    211: "Ley Antiterrorista",
    242: "Artículo 9.20 del Régimen Disciplinario del Ejército",
    243: "Cuadro médico de exclusiones del Servicio Militar",
}

ROMAN_TO_INT = {
    "I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8,
    "IX": 9, "X": 10, "XI": 11, "XII": 12, "XIII": 13, "XIV": 14, "XV": 15, "XVI": 16,
}

GUIONES_COMPUESTOS = (
    "anti-", "auto-", "co-", "ex-", "inter-", "macro-", "micro-", "multi-", "neo-",
    "no-", "pos-", "post-", "pre-", "pro-", "re-", "semi-", "socio-", "sub-", "super-",
    "tele-", "trans-", "vice-", "público-", "publico-", "político-", "politico-",
    "económico-", "economico-", "jurídico-", "juridico-", "técnico-", "tecnico-",
    "científico-", "cientifico-", "marítimo-", "maritimo-", "químico-", "quimico-",
    "histórico-", "historico-", "contencioso-", "con-", "0-", "1979-", "1982-", "1986-",
)

SIGLAS_TITULO = (
    "OTAN", "EE.UU", "CEE", "I+D+I", "I+D", "OPIS", "COCOM", "EUREKA", "CC.AA",
    "LODE", "LRU", "EGB", "BUP", "INEM", "INE", "INI", "INH", "INSS", "INSALUD",
    "INSERSO", "IRPF", "IVA", "IPC", "PIB", "OCDE", "OMS", "OMS", "CSIC", "RTVE",
    "TVE", "CIS", "FF.AA", "UMD", "FCI", "UNED", "MRP", "COAG", "COPA", "OPAS",
    "IDAS", "TRB", "IRYDA", "ICONA", "FORPA", "FSE", "FEDED", "FEDER", "IU",
)


def limpiar_texto(texto: str) -> str:
    texto = (
        texto.replace("\ufb01", "fi")
        .replace("\ufb02", "fl")
        .replace("\u00a0", " ")
    )
    texto = re.sub(r"[ \t]+", " ", texto)
    return texto.strip()


def unir_lineas(lineas: list[str]) -> str:
    out = ""
    for ln in lineas:
        ln = limpiar_texto(ln)
        if not ln:
            continue
        if not out:
            out = ln
            continue
        if out.endswith("-") and not out.endswith(" -"):
            ult = out.rsplit(" ", 1)[-1].lower()
            if any(ult.startswith(p) for p in GUIONES_COMPUESTOS):
                out = out + ln
            else:
                out = out[:-1] + ln
        else:
            out = out + " " + ln
    return out.strip()


def normalizar_titulo_mayus(titulo: str) -> str:
    s = titulo.strip().rstrip(".")
    if s.isupper():
        s = s[0] + s[1:].lower()
        for sigla in SIGLAS_TITULO:
            s = re.sub(rf"\b{re.escape(sigla.lower())}\b", sigla, s)
        s = re.sub(r"\bee\.uu\b", "EE.UU.", s, flags=re.I)
        s = re.sub(r"\bcc\.aa\b", "CC.AA.", s, flags=re.I)
        s = re.sub(r"\bff\.aa\b", "FF.AA.", s, flags=re.I)
        s = re.sub(r"\bizquierda unida\b", "Izquierda Unida", s, flags=re.I)
        s = re.sub(r"\bdel estado\b", "del Estado", s, flags=re.I)
        s = re.sub(r"\bestado de las autonomías\b", "Estado de las Autonomías", s, flags=re.I)
        s = re.sub(r"\bcomunidades autónomas\b", "Comunidades Autónomas", s, flags=re.I)
        s = re.sub(r"\bcomunidades europeas\b", "Comunidades Europeas", s, flags=re.I)
        s = re.sub(r"\badministración\b", "Administración", s, flags=re.I)
        s = re.sub(r"\bjusticia\b", "Justicia", s, flags=re.I)
    return s


def titulo_desde_texto(texto: str, max_len: int = 115) -> str:
    primera = texto.split("\n\n")[0].strip()
    for m in re.finditer(r"(?:\.(?:\s|$)|:(?:\s|$))", primera):
        pos = m.start()
        if pos < 12 or pos > 135:
            continue
        pref = primera[:pos]
        if re.search(r"\b(?:art|arts|núm|num|pág|pag|etc|dr|sr|sra|ej|p\.ej|ee\.uu|cc\.aa|ff\.aa)$", pref, re.I):
            continue
        return pref.strip().rstrip(".,;:")
    if len(primera) <= max_len:
        return primera.rstrip(".,;:")
    corte = primera[:max_len].rsplit(" ", 1)[0].rstrip(".,;:")
    return corte + "…"


def leer_filas_pagina(page: fitz.Page, pno: int) -> list[dict]:
    raw = []
    for b in page.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            spans = [s for s in l["spans"] if s["text"].strip()]
            if not spans:
                continue
            s0 = spans[0]
            sz = round(s0["size"], 1)
            fn = s0["font"]
            col = s0["color"]
            y0 = round(l["bbox"][1], 1)
            # Número de página en pie
            if fn == "CalistoMT" or y0 >= 775:
                continue
            txt = "".join(s["text"] for s in l["spans"])
            txt_clean = limpiar_texto(txt)
            if not txt_clean:
                continue
            raw.append({
                "pagina": pno,
                "x": round(l["bbox"][0], 1),
                "x1": round(l["bbox"][2], 1),
                "y": y0,
                "tam": sz,
                "fuente": fn,
                "color": col,
                "bold": "Bold" in fn,
                "texto": txt_clean,
            })
    raw.sort(key=lambda r: (round(r["y"] / 2.5), r["x"]))
    merged = []
    for r in raw:
        if merged and abs(r["y"] - merged[-1]["y"]) <= 2.5:
            prev = merged[-1]
            if prev["texto"] == "•" and prev["fuente"] == "Symbol":
                prev["marca"] = "•"
                prev["marca_x"] = prev["x"]
                prev["texto"] = r["texto"]
                prev["fuente"] = r["fuente"]
                prev["tam"] = r["tam"]
                prev["color"] = r["color"]
                prev["bold"] = r["bold"]
                prev["x_texto"] = r["x"]
                prev["x1"] = max(prev["x1"], r["x1"])
                continue
            gap = r["x"] - prev["x1"]
            sep = " " if gap > 1.5 else ""
            prev["texto"] = (prev["texto"] + sep + r["texto"]).strip()
            prev["x1"] = max(prev["x1"], r["x1"])
            prev["bold"] = prev["bold"] or r["bold"]
        else:
            item = dict(r)
            item["marca"] = None
            item["marca_x"] = None
            item["x_texto"] = r["x"]
            merged.append(item)
    return [m for m in merged if not (m["texto"] == "•" and m["fuente"] == "Symbol")]


def extraer_presentacion(doc: fitz.Document) -> str:
    parrafos: list[list[str]] = []
    cur: list[str] = []
    prev_y = None
    prev_p = None
    for pno in range(5, 11):
        filas = leer_filas_pagina(doc[pno - 1], pno)
        for f in filas:
            if pno == 5 and f["tam"] >= 13.0:
                continue
            if prev_y is not None and f["pagina"] == prev_p and (f["y"] - prev_y) > 18:
                if cur:
                    parrafos.append(cur)
                    cur = []
            elif prev_p is not None and f["pagina"] != prev_p:
                # Continuar párrafo entre páginas si la última línea no acabó en punto ni dos puntos
                if cur and cur[-1].rstrip().endswith((".", ":")):
                    parrafos.append(cur)
                    cur = []
            cur.append(f["texto"])
            prev_y = f["y"]
            prev_p = f["pagina"]
    if cur:
        parrafos.append(cur)
    return "\n\n".join(unir_lineas(p) for p in parrafos if p)


def agrupar_en_parrafos(filas: list[dict]) -> list[dict]:
    """Agrupa líneas contiguas en unidades de párrafo preservando marca/x/pagina."""
    items: list[dict] = []
    cur: dict | None = None
    for f in filas:
        es_cab_bloque = f["tam"] >= 13.5 and f["color"] == 0x993300
        if es_cab_bloque:
            if cur is not None:
                items.append(cur)
                cur = None
            if items and items[-1]["tipo"] == "bloque" and items[-1]["pagina"] == f["pagina"] and (f["y"] - items[-1]["last_y"]) < 24:
                items[-1]["lineas"].append(f["texto"])
                items[-1]["last_y"] = f["y"]
            else:
                items.append({"tipo": "bloque", "pagina": f["pagina"], "lineas": [f["texto"]], "last_y": f["y"]})
            continue

        # Detectar título de sección numerada: "1. TITULO EN MAYUSCULAS" (distinto de 1..3 en VIII.3 que son frases)
        m_sec_num = re.match(r"^(\d+)\.\s+(.+)$", f["texto"])
        es_sec_mayus = bool(m_sec_num and m_sec_num.group(2).rstrip(".").isupper() and len(m_sec_num.group(2)) > 2)
        if es_sec_mayus:
            if cur is not None:
                items.append(cur)
                cur = None
            if items and items[-1]["tipo"] == "sec_heading" and items[-1]["pagina"] == f["pagina"] and (f["y"] - items[-1]["last_y"]) < 20:
                items[-1]["lineas"].append(f["texto"])
                items[-1]["last_y"] = f["y"]
            else:
                items.append({"tipo": "sec_heading", "pagina": f["pagina"], "lineas": [f["texto"]], "last_y": f["y"], "x": f["x"]})
            continue

        # Continuación de título de sección en mayúsculas en la línea siguiente (p.ej. IX.1, XV.1)
        if (
            items
            and items[-1]["tipo"] == "sec_heading"
            and cur is None
            and items[-1]["pagina"] == f["pagina"]
            and (f["y"] - items[-1]["last_y"]) < 18
            and f["bold"]
            and f["texto"].rstrip(".").isupper()
        ):
            items[-1]["lineas"].append(f["texto"])
            items[-1]["last_y"] = f["y"]
            continue

        # Viñeta • nueva
        if f["marca"] == "•":
            if cur is not None:
                items.append(cur)
            cur = {"tipo": "bullet", "pagina": f["pagina"], "x": f["marca_x"], "x_texto": f["x_texto"], "lineas": [f["texto"]], "last_y": f["y"], "last_p": f["pagina"]}
            continue

        # Sub-item con letra a), b)... o número en VIII.3 (1., 2., 3.)
        m_let = re.match(r"^([a-m])\)\s+(.*)$", f["texto"])
        m_num_criterio = re.match(r"^([1-3])\.\s+(?!\s*$)(.+)$", f["texto"])
        if m_let and not (f["texto"].startswith("a)") and cur and cur["tipo"] == "para" and cur["last_y"] == f["y"]):
            if cur is not None:
                items.append(cur)
            cur = {"tipo": "letter", "letra": m_let.group(1), "pagina": f["pagina"], "x": f["x"], "x_texto": f["x"], "lineas": [f["texto"]], "last_y": f["y"], "last_p": f["pagina"], "bold": f["bold"]}
            continue
        if m_num_criterio and not m_num_criterio.group(2).rstrip(".").isupper():
            if cur is not None:
                items.append(cur)
            cur = {"tipo": "num_item", "num": int(m_num_criterio.group(1)), "pagina": f["pagina"], "x": f["x"], "x_texto": f["x"], "lineas": [f["texto"]], "last_y": f["y"], "last_p": f["pagina"]}
            continue

        # Continuación de párrafo/bullet/letter abierta o nuevo párrafo
        if cur is not None:
            mismo_p = f["pagina"] == cur["last_p"]
            dy = (f["y"] - cur["last_y"]) if mismo_p else 0
            # Salto vertical > 18 pt en la misma página = nuevo párrafo
            if mismo_p and dy > 18:
                items.append(cur)
                cur = {"tipo": "para", "pagina": f["pagina"], "x": f["x"], "x_texto": f["x_texto"], "lineas": [f["texto"]], "last_y": f["y"], "last_p": f["pagina"]}
            # Cambio de página: si la línea anterior terminó en punto y esta es prosa nueva en x=85 y el bloque abierto no es una viñeta con continuación sangrada
            elif not mismo_p and cur["tipo"] == "para" and cur["lineas"][-1].rstrip().endswith((".", ":")):
                items.append(cur)
                cur = {"tipo": "para", "pagina": f["pagina"], "x": f["x"], "x_texto": f["x_texto"], "lineas": [f["texto"]], "last_y": f["y"], "last_p": f["pagina"]}
            elif not mismo_p and cur["tipo"] == "bullet" and f["x_texto"] < 95 and cur["lineas"][-1].rstrip().endswith("."):
                items.append(cur)
                cur = {"tipo": "para", "pagina": f["pagina"], "x": f["x"], "x_texto": f["x_texto"], "lineas": [f["texto"]], "last_y": f["y"], "last_p": f["pagina"]}
            else:
                cur["lineas"].append(f["texto"])
                cur["last_y"] = f["y"]
                cur["last_p"] = f["pagina"]
        else:
            cur = {"tipo": "para", "pagina": f["pagina"], "x": f["x"], "x_texto": f["x_texto"], "lineas": [f["texto"]], "last_y": f["y"], "last_p": f["pagina"]}

    if cur is not None:
        items.append(cur)

    for it in items:
        it["texto"] = unir_lineas(it["lineas"])
    return items


def construir(pdf_path: str) -> dict:
    doc = fitz.open(pdf_path)
    assert len(doc) == PAGINAS, f"Esperadas {PAGINAS} páginas, hay {len(doc)}"

    presentacion_texto = extraer_presentacion(doc)

    todas_filas = []
    for pno in range(PRIMERA_PAGINA, len(doc) + 1):
        todas_filas.extend(leer_filas_pagina(doc[pno - 1], pno))

    items = agrupar_en_parrafos(todas_filas)

    # Dividir items por capítulo (bloque 1..16)
    capitulos: dict[int, list[dict]] = {}
    cur_b = 0
    bloques_meta: dict[int, dict] = {}
    for it in items:
        if it["tipo"] == "bloque":
            m = re.match(r"^([IVXLCDM]+)\.\s+(.+)$", it["texto"])
            assert m, f"Cabecera de bloque inesperada: {it['texto']!r}"
            bnum = ROMAN_TO_INT[m.group(1)]
            cur_b = bnum
            tit = normalizar_titulo_mayus(m.group(2))
            bloques_meta[bnum] = {
                "id": bnum,
                "titulo": tit,
                "lema": "",
                "cita": "",
                "intro": "",
                "pagina": it["pagina"],
            }
            capitulos[bnum] = []
        else:
            assert cur_b > 0
            capitulos[cur_b].append(it)

    assert len(bloques_meta) == 16, f"Esperados 16 capítulos, hay {len(bloques_meta)}"

    secciones: list[dict] = []
    medidas: list[dict] = []
    n_counter = 0

    def add_measure(bloque: int, sec_id: str, pagina: int, sub_idx: int | None, titulo: str, texto: str):
        nonlocal n_counter
        n_counter += 1
        cat = CATEGORIA_MEDIDA.get(n_counter, BLOQUE_CATEGORIA_BASE[bloque])
        texto_busqueda = f"{titulo}\n{texto}"
        medidas.append({
            "n": n_counter,
            "bloque": bloque,
            "seccion": sec_id,
            "pagina": pagina,
            "subapartado": sub_idx,
            "titulo": titulo,
            "tituloFrase": titulo,
            "texto": texto,
            "oculta": False,
            "categoria": cat,
            "colectivos": coincidencias(texto_busqueda, COLECTIVOS),
            "palancas": coincidencias(texto_busqueda, PALANCAS),
            "territorios": coincidencias(texto_busqueda, TERRITORIOS),
            "cifras": [],
            "plazo": None,
            "deroga": None,
        })

    def new_section(bloque: int, sec_num: int, titulo: str, pagina: int, intro: str = "") -> dict:
        s = {
            "id": f"{bloque}.{sec_num}",
            "bloque": bloque,
            "titulo": titulo,
            "tituloFrase": titulo,
            "intro": intro,
            "pagina": pagina,
            "subapartados": [],
        }
        secciones.append(s)
        return s

    for bnum in range(1, 17):
        citems = capitulos[bnum]
        bmeta = bloques_meta[bnum]

        # Caso 1: Capítulos sin apartados numerados (II, IV, VII, XII, XVI)
        if bnum in (2, 4, 7, 12, 16):
            sec = new_section(bnum, 1, bmeta["titulo"], bmeta["pagina"])
            if bnum == 12:
                sec["subapartados"] = [
                    {"titulo": "Criterios", "intro": ""},
                    {"titulo": "Medidas", "intro": ""},
                ]
            sub_xii = 0 if bnum == 12 else None
            intro_paras: list[str] = []
            saw_bullet = False
            i = 0
            while i < len(citems):
                it = citems[i]
                if it["tipo"] == "bullet":
                    saw_bullet = True
                    txt = it["texto"]
                    # Capturar sub-letras a), b), c) dentro de una viñeta (capítulo XII)
                    j = i + 1
                    sub_parts = [txt]
                    while j < len(citems) and citems[j]["tipo"] == "letter" and txt.rstrip().endswith(":"):
                        sub_parts.append("– " + citems[j]["texto"])
                        j += 1
                    full = "\n\n".join(sub_parts)
                    add_measure(bnum, sec["id"], it["pagina"], sub_xii, titulo_desde_texto(txt), full)
                    i = j
                    continue
                if not saw_bullet:
                    intro_paras.append(it["texto"])
                else:
                    # En XII, entre los 5 criterios y las 12 medidas hay una frase puente
                    if bnum == 12 and it["texto"].startswith("Para la consecución"):
                        sub_xii = 1
                        i += 1
                        continue
                    # En IV entre los dos grupos de viñetas hay "En su repercusión con el medio ambiente proponemos:"
                    if bnum == 4 and it["texto"].endswith(":"):
                        i += 1
                        continue
                    # Párrafo final con propuesta explícita (IV, VII, XVI)
                    add_measure(bnum, sec["id"], it["pagina"], sub_xii, titulo_desde_texto(it["texto"]), it["texto"])
                i += 1
            bmeta["intro"] = "\n\n".join(intro_paras)
            continue

        # Caso 2: Capítulo VI (10 medidas numeradas "1. ... 10.")
        if bnum == 6:
            sec = new_section(bnum, 1, "Diez medidas básicas en materia de ciencia e investigación", bmeta["pagina"])
            intro_paras = []
            i = 0
            while i < len(citems):
                it = citems[i]
                if it["tipo"] == "sec_heading":
                    m = re.match(r"^(\d+)\.\s+(.+)$", it["texto"])
                    tit = normalizar_titulo_mayus(m.group(2))
                    body = []
                    j = i + 1
                    while j < len(citems) and citems[j]["tipo"] != "sec_heading":
                        body.append(citems[j]["texto"])
                        j += 1
                    add_measure(bnum, sec["id"], it["pagina"], None, tit, "\n\n".join(body))
                    i = j
                    continue
                intro_paras.append(it["texto"])
                i += 1
            bmeta["intro"] = "\n\n".join(intro_paras)
            continue

        # Caso 3: Capítulos con apartados numerados (I, III, V, VIII, IX, X, XI, XIII, XIV, XV)
        intro_bloque: list[str] = []
        sec_idx = 0
        cur_sec = None
        cur_sub_idx: int | None = None
        saw_measure_in_sec = False
        sec_intro_paras: list[str] = []

        def flush_sec_intro():
            nonlocal sec_intro_paras
            if cur_sec is not None and sec_intro_paras:
                if cur_sub_idx is not None and cur_sec["subapartados"][cur_sub_idx]["intro"] == "" and not saw_measure_in_sec:
                    pass
                cur_sec["intro"] = "\n\n".join(sec_intro_paras)
                sec_intro_paras = []

        i = 0
        while i < len(citems):
            it = citems[i]
            if it["tipo"] == "sec_heading":
                flush_sec_intro()
                if cur_sec is None:
                    bmeta["intro"] = "\n\n".join(intro_bloque)
                m = re.match(r"^(\d+)\.\s+(.+)$", it["texto"])
                sec_idx += 1
                cur_sec = new_section(bnum, sec_idx, normalizar_titulo_mayus(m.group(2)), it["pagina"])
                cur_sub_idx = None
                saw_measure_in_sec = False
                sec_intro_paras = []
                i += 1
                continue

            if cur_sec is None:
                intro_bloque.append(it["texto"])
                i += 1
                continue

            # Capítulo I: cada párrafo en sus 6 secciones es una propuesta
            if bnum == 1:
                add_measure(bnum, cur_sec["id"], it["pagina"], None, titulo_desde_texto(it["texto"]), it["texto"])
                saw_measure_in_sec = True
                i += 1
                continue

            # Capítulo III, sección 1: a)..j) son propuestas; b) tiene reforma agraria + 8 viñetas
            if bnum == 3 and sec_idx == 1:
                if it["tipo"] == "letter":
                    letra = it["letra"]
                    if letra == "b":
                        sub_tit = "Reforma agraria y sector pesquero"
                        cur_sub_idx = len(cur_sec["subapartados"])
                        cur_sec["subapartados"].append({"titulo": sub_tit, "intro": ""})
                        # Separar "Proponemos una Reforma Agraria..." de "Otras medidas en el sector agrario y pesquero serán las siguientes:"
                        txt_b = re.sub(r"^[a-z]\)\s*", "", it["texto"]).strip()
                        split_m = re.search(r"\s*Otras medidas en el sector agrario y pesquero serán las siguientes:\s*$", txt_b)
                        prop_agraria = txt_b[:split_m.start()].strip() if split_m else txt_b
                        add_measure(bnum, cur_sec["id"], it["pagina"], cur_sub_idx, "Reforma agraria integral", prop_agraria)
                        i += 1
                        while i < len(citems) and citems[i]["tipo"] == "bullet":
                            b_it = citems[i]
                            add_measure(bnum, cur_sec["id"], b_it["pagina"], cur_sub_idx, titulo_desde_texto(b_it["texto"]), b_it["texto"])
                            i += 1
                        cur_sub_idx = None
                        saw_measure_in_sec = True
                        continue
                    else:
                        txt_l = re.sub(r"^[a-z]\)\s*", "", it["texto"]).strip()
                        paras_l = [txt_l]
                        j = i + 1
                        # En a) hay un segundo párrafo sobre Cajas de Ahorro
                        while j < len(citems) and citems[j]["tipo"] == "para":
                            paras_l.append(citems[j]["texto"])
                            j += 1
                        full_l = "\n\n".join(paras_l)
                        add_measure(bnum, cur_sec["id"], it["pagina"], None, titulo_desde_texto(txt_l), full_l)
                        saw_measure_in_sec = True
                        i = j
                        continue

            # Capítulo III, secciones 3, 4, 5: a), b)... son subapartados
            if bnum == 3 and sec_idx in (3, 4, 5) and it["tipo"] == "letter":
                flush_sec_intro()
                sub_raw = re.sub(r"^[a-z]\)\s*", "", it["texto"]).strip().rstrip(":")
                # En 4.a) el texto explica el Consejo antes de sus 2 viñetas
                if sec_idx == 4 and it["letra"] == "a":
                    sub_tit = "Creación del Consejo de Planificación"
                    sub_intro = it["texto"]
                else:
                    sub_tit = sub_raw
                    sub_intro = ""
                cur_sub_idx = len(cur_sec["subapartados"])
                cur_sec["subapartados"].append({"titulo": sub_tit, "intro": sub_intro})
                i += 1
                continue

            # Capítulo XI, secciones 1, 2, 3: a), b)... son propuestas
            if bnum == 11 and sec_idx in (1, 2, 3) and it["tipo"] == "letter":
                flush_sec_intro()
                txt_l = re.sub(r"^[a-z]\)\s*", "", it["texto"]).strip()
                add_measure(bnum, cur_sec["id"], it["pagina"], None, titulo_desde_texto(txt_l), txt_l)
                saw_measure_in_sec = True
                i += 1
                continue

            # Capítulo XI, sección 4: prosa única
            if bnum == 11 and sec_idx == 4 and it["tipo"] == "para":
                add_measure(bnum, cur_sec["id"], it["pagina"], None, "Erradicación del racismo", it["texto"])
                saw_measure_in_sec = True
                i += 1
                continue

            # Capítulo VIII, sección 3: criterios 1., 2., 3. (con sub-viñetas dentro de 3.) y párrafo final
            if bnum == 8 and sec_idx == 3:
                if it["tipo"] == "num_item":
                    flush_sec_intro()
                    txt_n = re.sub(r"^\d+\.\s*", "", it["texto"]).strip()
                    parts_n = [txt_n]
                    j = i + 1
                    while j < len(citems) and citems[j]["tipo"] == "bullet":
                        parts_n.append("– " + citems[j]["texto"])
                        j += 1
                    add_measure(bnum, cur_sec["id"], it["pagina"], None, titulo_desde_texto(txt_n), "\n\n".join(parts_n))
                    saw_measure_in_sec = True
                    i = j
                    continue
                if saw_measure_in_sec and it["tipo"] == "para":
                    if "modificar la Ley Reguladora" in it["texto"]:
                        add_measure(bnum, cur_sec["id"], it["pagina"], None, titulo_desde_texto(it["texto"]), it["texto"])
                    i += 1
                    continue

            # Viñetas estándar •
            if it["tipo"] == "bullet":
                flush_sec_intro()
                saw_measure_in_sec = True
                txt = it["texto"]
                j = i + 1
                sub_parts = [txt]
                tiene_sub_letras = txt.rstrip().endswith(":") or (bnum == 5 and sec_idx == 1 and "siguientes principios" in txt)
                while j < len(citems) and citems[j]["tipo"] == "letter" and tiene_sub_letras:
                    sub_parts.append("– " + citems[j]["texto"])
                    j += 1
                full = "\n\n".join(sub_parts)
                add_measure(bnum, cur_sec["id"], it["pagina"], cur_sub_idx, titulo_desde_texto(txt), full)
                i = j
                continue

            # Propuestas en prosa después de viñetas o epígrafe XV.6
            if it["tipo"] == "para":
                if bnum == 14 and sec_idx == 6 and saw_measure_in_sec and "Ministerio de la Mujer" in it["texto"]:
                    add_measure(bnum, cur_sec["id"], it["pagina"], cur_sub_idx, "Creación del Ministerio de la Mujer", it["texto"])
                    i += 1
                    continue
                if bnum == 15 and sec_idx == 6 and not saw_measure_in_sec:
                    add_measure(bnum, cur_sec["id"], it["pagina"], cur_sub_idx, "Residencias subvencionadas para jóvenes", it["texto"])
                    saw_measure_in_sec = True
                    i += 1
                    continue
                if not saw_measure_in_sec:
                    sec_intro_paras.append(it["texto"])
                i += 1
                continue

            i += 1

        flush_sec_intro()

    if TOTAL_MEDIDAS:
        assert len(medidas) == TOTAL_MEDIDAS, f"Esperadas {TOTAL_MEDIDAS} propuestas, hay {len(medidas)}"

    por_n = {m["n"]: m for m in medidas}
    for c in CIFRAS_PROGRAMA:
        m = por_n[c["medida"]]
        assert c["contexto"] in m["texto"], f"Contexto no hallado en #{c['medida']}: {c['contexto']}"
        if c["contexto"] not in m["cifras"]:
            m["cifras"].append(c["contexto"])
    for p in PLAZOS_PROGRAMA:
        m = por_n[p["medida"]]
        m["plazo"] = p["plazo"]
    for n_der, ley in DEROGA_MAP.items():
        m = por_n[n_der]
        assert "derog" in m["texto"].lower(), f"Medida #{n_der} no contiene 'derog'"
        m["deroga"] = ley

    return {
        "id": "iu",
        "partido": "Izquierda Unida",
        "siglas": "IU",
        "color": "#a91e22",
        "colorClaro": "#eac7c8",
        "resultados": ["iu"],
        "vacio": False,
        "programa": "El compromiso de Izquierda Unida con la sociedad española",
        "subtitulo": "Programa electoral para las elecciones legislativas del 22 de junio de 1986",
        "elecciones": "Elecciones generales · 22 de junio de 1986",
        "pdf": "/programas/iu-programa-22j-1986.pdf",
        "fuentePdf": FUENTE_PDF,
        "paginas": PAGINAS,
        "fechaPdf": "2001-09-02",
        "unidadMedida": "propuesta",
        "unidadMedidas": "propuestas",
        "observaciones": [
            f"El programa oficial se divide en 16 capítulos romanos sin numerar de forma correlativa sus propuestas: aquí se recogen {len(medidas)} propuestas numeradas del 1 al {len(medidas)} por su orden (viñetas «•», apartados con letra en Reforma de estructuras y Libertades/Justicia, las diez medidas numeradas de Ciencia y Tecnología y los párrafos con compromiso explícito).",
            "La fecha del PDF (2001-09-02) corresponde a la digitalización conservada en el archivo histórico de Izquierda Unida.",
        ],
        "presentacion": {
            "titulo": "Preámbulo para españolas y españoles",
            "texto": presentacion_texto,
        },
        "cifras": CIFRAS_PROGRAMA,
        "plazos": PLAZOS_PROGRAMA,
        "ordenPlazos": ORDEN_PLAZOS,
        "verbos": [],
        "bloques": [bloques_meta[k] for k in sorted(bloques_meta)],
        "secciones": secciones,
        "medidas": medidas,
    }


def main():
    if len(sys.argv) < 3:
        print("Uso: python scripts/extract_iu_1986.py <pdf> <salida.json> [--depurar <volcado.txt>]")
        sys.exit(1)
    pdf_path = sys.argv[1]
    out_path = sys.argv[2]
    depurar = None
    if "--depurar" in sys.argv:
        idx = sys.argv.index("--depurar")
        depurar = sys.argv[idx + 1]

    data = construir(pdf_path)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {out_path}: {len(data['bloques'])} bloques, {len(data['secciones'])} secciones, {len(data['medidas'])} propuestas")

    if depurar:
        lines = []
        for m in data["medidas"]:
            lines.append(f"#{m['n']} [B{m['bloque']} S{m['seccion']} p.{m['pagina']} cat={m['categoria']}] ({m['subapartado'] if m['subapartado'] is not None else '-'})")
            lines.append(f"  TIT: {m['titulo']}")
            lines.append(f"  TXT: {m['texto']}")
            lines.append("")
        Path(depurar).write_text("\n".join(lines), encoding="utf-8")
        print(f"Volcado en {depurar}")


if __name__ == "__main__":
    main()
