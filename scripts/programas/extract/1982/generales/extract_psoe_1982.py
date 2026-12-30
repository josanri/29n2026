"""Extrae el programa del PSOE («Por el cambio») para las elecciones generales del 28 de octubre de 1982.

El PDF oficial (47 páginas) es un escaneo sin capa de texto a dos columnas por página, leído con
Windows OCR (`es-ES`) a 300 dpi en `.cache/1982/psoe-ocr/d300/`:
- Páginas 1-2: portada («Por el cambio» / Partido Socialista Obrero Español).
- Páginas 3-4: índice completo.
- Páginas 5-6: presentación («Las próximas elecciones generales...»).
- Páginas 7-21: Bloque I, «La crisis económica y el empleo».
- Páginas 22-32: Bloque II, «Una sociedad más justa e igualitaria».
- Páginas 33-39: Bloque III, «Una sociedad más libre».
- Páginas 40-44: Bloque IV, «La reforma de la Administración y el Estado de las Autonomías».
- Páginas 45-47: Bloque V, «La política exterior de España».

Uso: python scripts/extract_psoe_1982.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

ROOT = Path(__file__).resolve().parents[5]
OCR_DIR = ROOT / ".cache" / "1982" / "psoe-ocr" / "d300"
PAGINAS = 47
FUENTE_PDF = "https://www.psoe.es/transparencia/informacion-politica-organizativa/programa/"

GUIONES_COMPUESTOS = (
    "socio-", "técnico-", "económico-", "político-", "macro-", "infra-", "agro-", "anti-", "auto-", "semi-", "multi-", "re-", "co-", "sub-", "pre-", "inter-", "extra-", "ultra-", "post-",
)

RAW_LINE_FIXES = [
    (r"^4\.S\.", "4.5."),
    (r"^3\.10i\s+", "3.10. "),
    (r"^4,6,\s+", "4.6. "),
    (r"^3\.2\*\s+", "3.2. "),
    (r"^3\.2\.\}\s*,\s*", "3.2.1. "),
    (r"^S\.\s+LAS RELACIONES LABORALES", "5. LAS RELACIONES LABORALES"),
    (r"^l\.\s+", "1. "),
]

OCR_FIXES = [
    (r"\bEI\b", "El"),
    (r"\beI\b", "el"),
    (r"\bE\) ", "El "),
    (r"\bE\.s ", "Es "),
    (r"\b10 (?=(?:que|referente|contrario|cual|más|razonable|internacional|conjuga|demás|largo|pactado|anterior)\b)", "lo "),
    (r"\bIOS'?\b", "los"),
    (r"\[os\b", "los"),
    (r"\b\[a\b", "la"),
    (r"\bfos\b", "los"),
    (r"\b18 agricultura\b", "la agricultura"),
    (r"\bapolüción\b", "aportación"),
    (r"\bmayores de años\b", "mayores de 60 años"),
    (r"\bfuerte\.\s*mente\b", "fuertemente"),
    (r"\bencientes\b", "eficientes"),
    (r"\btrabqjo\b", "trabajo"),
    (r"\btrabqja", "trabaja"),
    (r"\btrabQia\w*\b", "trabaja"),
    (r"\btrabQiadores\b", "trabajadores"),
    (r"\bAdnünistraeión del Estao\b", "Administración del Estado"),
    (r"\bdemocrático través\b", "democrático a través"),
    (r"\bPolíüca\b", "Política"),
    (r"\bgesüón\b", "gestión"),
    (r"\banfterrorista\b", "antiterrorista"),
    (r"\b\[kntro\b", "Dentro"),
    (r"\bmrcará\b", "marcará"),
    (r"\brmrcará\b", "marcará"),
    (r"\bpam crear\b", "para crear"),
    (r"\bfunciommiento\b", "funcionamiento"),
    (r"\bxcibió\b", "recibió"),
    (r"\badmuarl\b", "Adecuar"),
    (r"\bAdmuarl\b", "Adecuar"),
    (r"\brefonx\b", "reforma"),
    (r"\b%cial\b", "Social"),
    (r"\bfamiliu\b", "familia"),
    (r"\blabor»les\b", "laborales"),
    (r"\btlpo\b", "tipo"),
    (r"\binstmmentos\b", "instrumentos"),
    (r"\bdeynocráiico\b", "democrático"),
    (r"\bdoy millones\b", "dos millones"),
    (r"\bsocia,\b", "social,"),
    (r"\bcorno\b", "como"),
    (r"\bjomada\b", "jornada"),
    (r"\ben tomo a\b", "en torno a"),
    (r"\bcrecifffento\b", "crecimiento"),
    (r"\bCarMn\b", "Carbón"),
    (r"\bRefon•nará\b", "Reformará"),
    (r"\bestablcccr\b", "Establecer"),
    (r"\bEstablcccr\b", "Establecer"),
    (r"\bSc transferirán\b", "Se transferirán"),
    (r"\bI\.;a actividad\b", "La actividad"),
    (r"\bdc\b", "de"),
    (r"\bcn\b", "en"),
    (r"\bcl\b", "el"),
    (r"\bta cooperación\b", "la cooperación"),
    (r"\bChará\b", "Luchará"),
    (r"\bta agricultura\b", "la agricultura"),
    (r"\ba1\b", "al"),
    (r"\bde ka mejora\b", "de la mejora"),
    (r"\bPanido Socialista\b", "Partido Socialista"),
    (r"\bgue el\b", "que el"),
    (r"\bmodemizará\b", "modernizará"),
    (r"\bauténücas\b", "auténticas"),
    (r"\ben•fsión\b", "emisión"),
    (r"\bpredelictua•\s*les\b", "predelictuales"),
    (r"\ba•\.tual\b", "actual"),
    (r"\bcomu•\s*nidad\b", "comunidad"),
    (r"\btien•a\b", "tierra"),
    (r"\bpri•\s*vado\b", "privado"),
    (r"\bempe•\s*zando\b", "empezando"),
    (r"\bdepende de •\s*su\b", "depende de su"),
    (r"\breal •ante la\b", "real ante la"),
    (r"\bla sociedad\*", "la sociedad."),
    (r"\bconstitucional\*", "constitucional."),
    (r"\bde\s+•\s*", "de "),
    (r"\s*•\s*", " "),
    (r"\bc \)", "c)"),
    (r"\bTocoginecologí;", "Tocoginecología"),
    (r"\^", ""),
    (r"^[-—•]+\s*", ""),
    (r"^(?:\d{1,2})[.,]\s+(?=[A-ZÁÉÍÓÚÑ])", ""),
    (r"\s+([,.;:])", r"\1"),
    (r" {2,}", " "),
]

BLOQUES_META = [
    (1, "La crisis económica y el empleo", 7),
    (2, "Una sociedad más justa e igualitaria", 22),
    (3, "Una sociedad más libre", 33),
    (4, "La reforma de la Administración y el Estado de las Autonomías", 40),
    (5, "La política exterior de España", 45),
]

BLOQUE_SECCION_BASE_CAT = {
    1: "empleo",
    2: "social",
    3: "democracia",
    4: "administracion",
    5: "exterior",
}

CAT_POR_SECCION = {
    "1.1": "empleo",
    "1.2": "administracion",
    "1.3": "rural",
    "1.4": "rural",
    "1.5": "innovacion",
    "1.6": "innovacion",
    "1.7": "energia",
    "1.8": "infraestructuras",
    "1.9": "infraestructuras",
    "1.10": "rural",
    "1.11": "innovacion",
    "1.12": "innovacion",
    "1.13": "innovacion",
    "1.14": "administracion",
    "1.15": "fiscalidad",
    "1.16": "exterior",
    "1.17": "fiscalidad",
    "1.18": "empleo",
    "2.1": "social",
    "2.2": "empleo",
    "2.3": "educacion",
    "2.4": "educacion",
    "2.5": "identidad",
    "2.6": "vivienda",
    "2.7": "sanidad",
    "2.8": "social",
    "2.9": "social",
    "2.10": "familia",
    "2.11": "social",
    "2.12": "inmigracion",
    "2.13": "energia",
    "2.14": "social",
    "3.1": "democracia",
    "3.2": "justicia",
    "3.3": "justicia",
    "3.4": "seguridad",
    "3.5": "defensa",
    "4.1": "administracion",
    "4.2": "administracion",
    "4.3": "territorio",
    "5.1": "exterior",
}


def limpiar_ocr(texto: str) -> str:
    for pat, rep in OCR_FIXES:
        texto = re.sub(pat, rep, texto)
    return re.sub(r"[ \t]+", " ", texto).strip()


def unir_lineas(lineas: list[str]) -> str:
    out = ""
    for ln in lineas:
        ln = re.sub(r"[ \t]+", " ", ln).strip()
        if not ln:
            continue
        if not out:
            out = ln
            continue
        if out.endswith("-") and not out.endswith(" -") and not out.endswith("—"):
            ult = out.rsplit(" ", 1)[-1].lower()
            if any(ult.startswith(p) for p in GUIONES_COMPUESTOS):
                out = out + ln
            else:
                out = out[:-1] + ln
        else:
            out = out + " " + ln
    return limpiar_ocr(out)


def cargar_lineas_ordenadas() -> list[dict]:
    todas: list[dict] = []
    for pno in range(5, PAGINAS + 1):
        jf = OCR_DIR / f"p{pno:03d}.json"
        raw = json.loads(jf.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            raw = [raw]
        body = [r for r in raw if not (r["y0"] > 3230 and len(r["t"].strip()) <= 3)]
        banners = [r for r in body if r["y0"] < 1500 and r["x0"] < 1050 and r["x1"] > 1450]
        cands = [r for r in body if r not in banners]
        long_lines = [r for r in cands if (r["x1"] - r["x0"]) > 200]
        min_x = min((r["x0"] for r in long_lines), default=200)
        max_x = max((r["x1"] for r in long_lines), default=2200)
        gutter_x = (min_x + max_x) / 2
        col0 = sorted([r for r in cands if r["x0"] < gutter_x - 30], key=lambda r: (r["y0"], r["x0"]))
        col1 = sorted([r for r in cands if r["x0"] >= gutter_x - 30], key=lambda r: (r["y0"], r["x0"]))
        banners.sort(key=lambda r: r["y0"])

        for col_id, grp in [("B", banners), ("C0", col0), ("C1", col1)]:
            col_long = [r["x0"] for r in grp if (r["x1"] - r["x0"]) > 500 and not r["t"].strip().startswith(("—", "-", "l.", "1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9."))]
            col_left = min(col_long) if col_long else (200 if col_id == "C0" else 1300)
            col_right = max((r["x1"] for r in grp), default=col_left + 950)
            for r in grp:
                t = r["t"].strip()
                if col_id == "C0" and t in ("1.", "I.", "II.", "III.", "IV.", "V.") and r["y0"] < 1500 and (r["x1"] - r["x0"]) < 80:
                    continue
                for pat, rep in RAW_LINE_FIXES:
                    t = re.sub(pat, rep, t)
                todas.append({**r, "t": t, "pagina": pno, "col": col_id, "col_left": col_left, "col_right": col_right})
    return todas


def bloque_de_pagina(pno: int) -> int:
    if pno < 7:
        return 0
    if pno < 22:
        return 1
    if pno < 33:
        return 2
    if pno < 40:
        return 3
    if pno < 45:
        return 4
    return 5


HEAD_NUM_RE = re.compile(r"^(\d{1,2}(?:\.\d{1,2}){0,3})[.,*]?\s+(.+)$")


def titulo_desde_texto(texto: str, max_len: int = 115) -> str:
    primera = texto.split("\n")[0].strip()
    for m in re.finditer(r"(?:\.(?:\s|$)|:(?:\s|$))", primera):
        pos = m.start()
        if 12 <= pos <= 130:
            pref = primera[:pos]
            if not re.search(r"\b(?:etc|art|arts|núm|ee\.uu)$", pref, re.I):
                return pref.strip().rstrip(".,;:")
    if len(primera) <= max_len:
        return primera.rstrip(".,;:")
    return primera[:max_len].rsplit(" ", 1)[0].rstrip(".,;:") + "…"


def construir(pdf_path: str) -> dict:
    doc = fitz.open(pdf_path)
    assert len(doc) == PAGINAS, f"Esperadas {PAGINAS} páginas, hay {len(doc)}"
    lines = cargar_lineas_ordenadas()

    intro_lines = [r for r in lines if r["pagina"] <= 6]
    presentacion_paras: list[list[str]] = []
    cur_p: list[str] = []
    prev = None
    for r in intro_lines:
        dy = (r["y0"] - prev["y0"]) if (prev and prev["pagina"] == r["pagina"] and prev["col"] == r["col"]) else 999
        indent = r["x0"] >= r["col_left"] + 25
        if cur_p and ((indent and dy >= 42) or (dy >= 65)):
            presentacion_paras.append(cur_p)
            cur_p = [r["t"]]
        else:
            cur_p.append(r["t"])
        prev = r
    if cur_p:
        presentacion_paras.append(cur_p)
    presentacion_texto = "\n\n".join(unir_lineas(p) for p in presentacion_paras)

    body_lines = [r for r in lines if r["pagina"] >= 7 and r["col"] != "B"]

    items: list[dict] = []
    cur: dict | None = None

    def unir_lineas_raw(ls: list[str]) -> str:
        out = ""
        for ln in ls:
            ln = re.sub(r"[ \t]+", " ", ln).strip()
            if not ln:
                continue
            if not out:
                out = ln
                continue
            if out.endswith("-") and not out.endswith(" -") and not out.endswith("—"):
                ult = out.rsplit(" ", 1)[-1].lower()
                if any(ult.startswith(p) for p in GUIONES_COMPUESTOS):
                    out = out + ln
                else:
                    out = out[:-1] + ln
            else:
                out = out + " " + ln
        return out

    def flush():
        nonlocal cur
        if cur is not None:
            txt = unir_lineas_raw(cur["lineas"])
            if txt:
                items.append({**cur, "texto": txt})
            cur = None

    prev = None
    for r in body_lines:
        pno = r["pagina"]
        t = r["t"]
        same_col = prev is not None and prev["pagina"] == pno and prev["col"] == r["col"]
        dy = (r["y0"] - prev["y0"]) if same_col else 999
        width = r["x1"] - r["x0"]
        indent = (r["x0"] - r["col_left"]) >= 25
        is_bullet = bool(re.match(r"^(?:[-—•]+)\s+", t))
        is_num_start = bool(re.match(r"^(?:\d{1,2}(?:\.\d+)*|[IVX]+)[.,*]?\s+[A-ZÁÉÍÓÚÑ]", t)) and not re.match(r"^\d{1,2}\s+(?:años|horas|por|días|pesetas|millones)", t)
        if pno == 30 and re.match(r"^[a-c]\)\s+", t):
            is_bullet = True

        prev_ended = prev is not None and prev["t"].rstrip().endswith((".", ":", "!", "?"))
        is_gap = same_col and dy >= 62
        prev_short_and_ended = prev is not None and prev_ended and (prev["x1"] - prev["col_left"]) < 780

        # En viñetas (is_bullet), las líneas envueltas siguientes están sangradas (+62 px) y NO deben romper párrafo salvo que termine un bullet o haya hueco > 62
        in_bullet = cur is not None and cur["is_bullet"]
        if in_bullet:
            new_block = (
                is_bullet
                or is_num_start
                or is_gap
                or (not same_col and prev_ended and prev_short_and_ended)
            )
        else:
            new_block = (
                cur is None
                or is_bullet
                or is_num_start
                or is_gap
                or (same_col and indent and dy >= 42 and prev_ended)
                or (not same_col and prev_ended and (indent or prev_short_and_ended))
            )

        # Cabecera de 2 líneas: mantener unida si la primera no acaba en punto y es corta
        if cur is not None and not is_bullet and not is_num_start and same_col and dy < 62 and (cur["lineas"][0].isupper() or re.match(r"^\d+(?:\.\d+)+\s+", cur["lineas"][0])) and len(" ".join(cur["lineas"])) < 70 and not cur["lineas"][-1].endswith((".", ":")):
            new_block = False

        if new_block:
            flush()
            cur = {"pagina": pno, "bloque": bloque_de_pagina(pno), "lineas": [t], "is_bullet": is_bullet, "is_num": is_num_start, "x0": r["x0"], "col_left": r["col_left"], "max_w": width}
        else:
            cur["lineas"].append(t)
            cur["max_w"] = max(cur["max_w"], width)
        prev = r
    flush()

    bloques = [{"id": bid, "titulo": tit, "lema": "", "cita": "", "intro": "", "pagina": pag} for bid, tit, pag in BLOQUES_META]
    secciones: list[dict] = []
    medidas: list[dict] = []
    n_counter = 0

    cur_bloque = 1
    b1_map = {
        "1": ("1.1", "Crear empleo, objetivo prioritario"),
        "2": ("1.2", "La planificación concertada"),
        "3.1": ("1.3", "El sector agrario: la agricultura, la ganadería y los montes"),
        "3.2": ("1.4", "La pesca"),
        "3.3": ("1.5", "Política industrial"),
        "3.4": ("1.6", "Electrónica, Informática y Telecomunicaciones"),
        "3.5": ("1.7", "La energía"),
        "3.6": ("1.8", "Obras Públicas"),
        "3.7": ("1.9", "Transporte"),
        "3.8": ("1.10", "Turismo"),
        "3.9": ("1.11", "Comercio interior"),
        "3.10": ("1.12", "La política científica y tecnológica"),
        "4.1": ("1.13", "La empresa privada y la pequeña y mediana empresa"),
        "4.3": ("1.14", "Política de precios y política monetaria"),
        "4.5": ("1.15", "La política financiera"),
        "4.6": ("1.16", "Sector exterior"),
        "4.7": ("1.17", "Sector público, presupuestos y reforma tributaria"),
        "5": ("1.18", "Las relaciones laborales"),
    }

    sec_by_id: dict[str, dict] = {}

    def get_or_create_sec(sid: str, b_id: int, titulo: str, pno: int) -> dict:
        if sid not in sec_by_id:
            s = {"id": sid, "bloque": b_id, "titulo": titulo, "tituloFrase": titulo, "intro": "", "pagina": pno, "subapartados": []}
            sec_by_id[sid] = s
            secciones.append(s)
        return sec_by_id[sid]

    cur_sec: dict | None = None
    cur_sub_idx: int | None = None
    seen_measure_in_leaf = False

    PROPUESTA_RE = re.compile(
        r"\b(?:se\s+(?:creará|crearán|fomentará|fomentarán|potenciará|potenciarán|establecerá|establecerán|modificará|modificarán|promocionarán|difundirá|rebajará|marcará|apoyará|extenderá|dará|fijará|mantendrá|recomendará|constituirá|procederá|reordenará|ordenará|desarrollará|ampliará|reestructurará|impulsará|centralizará|atenderá|favorecerá|garantizará|asegurará|implantará|revisará|orientará|aplicará|publicará|integrará|simplificará|mejorará|dotará|suprimirá|derogará|regulará|modernizará|reconstruirá|consolidará|destinará|incrementará|reducirá|priorizará|realizará|elaborará|reformará|propondrá|presentará|promulgará|actualizará|arbitrará|negociará|defenderá|adoptará|arbitrarán)|(?:crearemos|fomentaremos|impulsaremos|promoveremos|potenciaremos|reformaremos|estableceremos|garantizaremos|aseguraremos|aprobará|iniciará)|(?:El PSOE|El Gobierno socialista)\s+(?:se propone|extenderá|exigirá|garantizará|impulsará|desarrollará|creará|establecerá|aplicará|defenderá|propone|apoyará))\b",
        re.I,
    )
    SOLO_INTRO_RE = re.compile(r"(?:las siguientes|siguientes medidas|los siguientes criterios|nos comprometemos a|se llevará a cabo):$|en los siguientes (?:criterios|aspectos|puntos|principios)|se basará en:|tendrá como líneas", re.I)

    CIFRAS_REGEXES = [
        (r"más de dos millones de parados", "2.000.000", "personas paradas", "paro estimado al inicio de la campaña"),
        (r"más de 800\.000 empleos netos", "800.000", "empleos netos", "objetivo de creación de empleo en cuatro años"),
        (r"en un veinte por ciento la cotización empresarial", "20 %", "reducción cotización empresarial", "reducción de cotizaciones a la Seguridad Social"),
        (r"a los 64 años", "64 años", "edad de jubilación", "rebaja general de la edad de jubilación en un año"),
        (r"a los 59 años", "59 años", "jubilación anticipada", "edad de inicio para jubilaciones anticipadas con coeficientes reductores"),
        (r"rebaja de 6 meses cada año", "6 meses/año", "reducción progresiva", "ritmo anual de rebaja de la edad de jubilación"),
        (r"hasta los 16 años", "16 años", "escolarización plena", "extensión de la escolarización plena obligatoria"),
        (r"hasta los 18 años", "18 años", "edad escolarización", "prolongación voluntaria de la escolarización"),
        (r"40 horas semanales", "40 horas", "jornada semanal", "jornada laboral legal en el primer año"),
        (r"35 horas", "35 horas", "jornada objetivo", "objetivo de jornada laboral semanal"),
        (r"30 días las vacaciones anuales", "30 días", "vacaciones anuales", "duración legal mínima de las vacaciones anuales"),
        (r"35 pesetas de cada 100", "35 %", "gasto público / PIB", "peso de las Administraciones Públicas mencionado"),
    ]

    cifras_globales = []
    plazos_globales = []

    def registrar_medida(txt_limpio: str, pag: int):
        nonlocal n_counter
        n_counter += 1
        tit = titulo_desde_texto(txt_limpio)
        sid = cur_sec["id"]
        b_id = cur_sec["bloque"]
        cat = CAT_POR_SECCION.get(sid, BLOQUE_SECCION_BASE_CAT[b_id])
        tl = txt_limpio.lower()
        if sid == "1.17":
            cat = "administracion" if "presupuest" in tl and "tribut" not in tl and "impuest" not in tl else "fiscalidad"
        elif sid == "1.14" and any(k in tl for k in ("monetaria", "interés", "crédito", "banco de españa", "inflación")):
            cat = "fiscalidad"
        elif sid == "2.5" and any(k in tl for k in ("deporte", "educación física", "federaciones", "instalaciones deportivas")):
            cat = "social"
        elif sid == "3.1" and "sindical" in tl:
            cat = "empleo"
        elif sid == "4.3" and any(k in tl for k in ("municipal", "locales", "ayuntamiento")):
            cat = "territorio"

        cifras = []
        for pat, val, unit, desc in CIFRAS_REGEXES:
            m_c = re.search(pat, txt_limpio, re.I)
            if m_c:
                ctx = m_c.group(0)
                if ctx not in cifras:
                    cifras.append(ctx)
                    cifras_globales.append({"valor": val, "unidad": unit, "texto": desc, "contexto": ctx, "medida": n_counter})
        plazo = None
        for p_pat, p_lbl in [(r"en el plazo de un año|durante el primer año", "Primer año"), (r"cuatro años", "Cuatro años (legislatura)"), (r"de inmediato|con carácter urgente|urgente", "Inmediata"), (r"a medio plazo", "Medio plazo")]:
            if re.search(p_pat, tl):
                plazo = p_lbl
                plazos_globales.append({"plazo": p_lbl, "texto": tit, "medida": n_counter})
                break

        deroga = None
        if "derogación de la ley de peligrosidad social" in tl:
            deroga = "Ley de Peligrosidad y Rehabilitación Social"
        elif "derogará la actual ley de estatutos de centros" in tl:
            deroga = "Ley Orgánica por la que se regula el Estatuto de Centros Escolares"

        busq = f"{tit}\n{txt_limpio}"
        medidas.append({
            "n": n_counter,
            "bloque": b_id,
            "seccion": sid,
            "pagina": pag,
            "subapartado": cur_sub_idx,
            "titulo": tit,
            "tituloFrase": tit,
            "texto": txt_limpio,
            "oculta": False,
            "categoria": cat,
            "colectivos": coincidencias(busq, COLECTIVOS),
            "palancas": coincidencias(busq, PALANCAS),
            "territorios": coincidencias(busq, TERRITORIOS),
            "cifras": cifras,
            "plazo": plazo,
            "deroga": deroga,
        })

    for it in items:
        raw_txt = it["texto"].strip()
        pno = it["pagina"]
        b_id = it["bloque"]
        if b_id != cur_bloque:
            cur_bloque = b_id
            cur_sec = None
            cur_sub_idx = None
            seen_measure_in_leaf = False

        m_num = HEAD_NUM_RE.match(raw_txt)
        is_all_caps_sec = (
            raw_txt.replace(",", "").replace(".", "").isupper()
            and len(raw_txt) <= 85
            and re.match(r"^(?:\d+[.,]?\s+)?[A-ZÁÉÍÓÚÑ]", raw_txt)
        )

        if b_id == 1 and re.match(r"^(?:3\.?\s+LA MODERNIZACION|4\.?\s+EL FUNCIONAMIENTO)", raw_txt, re.I):
            continue

        handled_header = False
        if b_id == 1 and m_num:
            code = m_num.group(1)
            rest = m_num.group(2).strip()
            if code in b1_map and (len(rest) <= 75 or code in ("4.1", "4.3", "4.5", "4.6", "4.7")):
                sid, stit = b1_map[code]
                cur_sec = get_or_create_sec(sid, 1, stit, pno)
                cur_sub_idx = None
                seen_measure_in_leaf = False
                handled_header = True
                if len(rest) > 75 and not is_all_caps_sec:
                    handled_header = False
            elif code in ("4.2", "4.4") and len(rest) <= 75:
                subt = limpiar_ocr(rest)
                if cur_sec:
                    cur_sec["subapartados"].append({"titulo": subt, "intro": ""})
                    cur_sub_idx = len(cur_sec["subapartados"]) - 1
                    seen_measure_in_leaf = False
                handled_header = True
            elif len(code.split(".")) >= 3 and len(rest) > 3:
                if cur_sec is None:
                    cur_sec = get_or_create_sec("1.1", 1, b1_map["1"][1], pno)
                m_split = re.match(r"^([^.]{3,55})\.\s+(.+)$", rest)
                if m_split:
                    sub_tit = limpiar_ocr(m_split.group(1))
                    body_rest = limpiar_ocr(m_split.group(2))
                    cur_sec["subapartados"].append({"titulo": sub_tit, "intro": ""})
                    cur_sub_idx = len(cur_sec["subapartados"]) - 1
                    seen_measure_in_leaf = False
                    if PROPUESTA_RE.search(body_rest):
                        registrar_medida(body_rest, pno)
                        seen_measure_in_leaf = True
                    else:
                        cur_sec["subapartados"][cur_sub_idx]["intro"] = body_rest
                else:
                    sub_tit = limpiar_ocr(rest.rstrip(".:"))
                    cur_sec["subapartados"].append({"titulo": sub_tit, "intro": ""})
                    cur_sub_idx = len(cur_sec["subapartados"]) - 1
                    seen_measure_in_leaf = False
                handled_header = True
            elif code in ("1", "2", "3") and re.match(r"^(?:La reforma del Presupuesto|La reforma del sector público|La reforma tributaria)", rest, re.I):
                cur_sec = get_or_create_sec("1.17", 1, b1_map["4.7"][1], pno)
                cur_sec["subapartados"].append({"titulo": limpiar_ocr(rest), "intro": ""})
                cur_sub_idx = len(cur_sec["subapartados"]) - 1
                seen_measure_in_leaf = False
                handled_header = True
            elif len(code.split(".")) == 2 and code.startswith("5.") and len(rest) <= 75 and cur_sec is not None:
                cur_sec["subapartados"].append({"titulo": limpiar_ocr(rest.rstrip(".:")), "intro": ""})
                cur_sub_idx = len(cur_sec["subapartados"]) - 1
                seen_measure_in_leaf = False
                handled_header = True

        elif b_id in (2, 3, 4) and m_num:
            code = m_num.group(1)
            rest = m_num.group(2).strip()
            parts = code.split(".")
            is_top_sec_code = (
                len(parts) == 1
                and 1 <= int(code) <= 14
                and (
                    is_all_caps_sec
                    or (b_id == 2 and len(rest) <= 45 and not it["is_bullet"] and not rest.startswith(("Se ", "En ", "El ", "La ", "Los ", "Creación", "Promulgar", "Establecer", "Establcccr", "Potenciar", "Las ", "Para ")) and not rest.endswith("."))
                    or (b_id == 3 and len(rest) <= 55 and re.match(r"^(?:DERECHOS|LA REFORMA|REFORMAR|SEGURIDAD|LA DEFENSA)", rest, re.I))
                    or (b_id == 4 and len(rest) <= 75 and re.match(r"^(?:EL ESTADO|LA ADMINISTRACION|LA ORGANIZACION)", rest, re.I))
                )
            )
            if is_top_sec_code:
                sid = f"{b_id}.{int(code)}"
                stit_map = {
                    "2.1": "Seguridad Social", "2.2": "Protección a los desempleados", "2.3": "Educación",
                    "2.4": "La Universidad", "2.5": "Cultura y deporte", "2.6": "Urbanismo y vivienda",
                    "2.7": "La salud", "2.8": "Programa de servicios sociales", "2.9": "La mujer",
                    "2.10": "Los jóvenes", "2.11": "Tercera edad", "2.12": "La emigración",
                    "2.13": "Medio ambiente", "2.14": "La defensa del consumidor",
                    "3.1": "Derechos fundamentales y libertades públicas", "3.2": "La reforma de la Administración de Justicia",
                    "3.3": "Reformar las instituciones penitenciarias", "3.4": "Seguridad ciudadana", "3.5": "La defensa nacional",
                    "4.1": "El Estado como instrumento del cambio social", "4.2": "La Administración al servicio de los ciudadanos", "4.3": "La organización territorial del Estado",
                }
                cur_sec = get_or_create_sec(sid, b_id, stit_map.get(sid, limpiar_ocr(rest).capitalize()), pno)
                cur_sub_idx = None
                seen_measure_in_leaf = False
                handled_header = True
            elif len(parts) >= 2 and cur_sec is not None and len(rest) <= 180 and not it["is_bullet"]:
                m_split = re.match(r"^([^.]{3,75})\.\s+(.+)$", rest)
                if m_split and len(parts) >= 3:
                    sub_tit = limpiar_ocr(m_split.group(1))
                    body_rest = limpiar_ocr(m_split.group(2))
                    cur_sec["subapartados"].append({"titulo": sub_tit, "intro": ""})
                    cur_sub_idx = len(cur_sec["subapartados"]) - 1
                    seen_measure_in_leaf = False
                    if PROPUESTA_RE.search(body_rest):
                        registrar_medida(body_rest, pno)
                        seen_measure_in_leaf = True
                    else:
                        cur_sec["subapartados"][cur_sub_idx]["intro"] = body_rest
                    handled_header = True
                elif len(rest) <= 95 and not rest.endswith(","):
                    cur_sec["subapartados"].append({"titulo": limpiar_ocr(rest.rstrip(".:")), "intro": ""})
                    cur_sub_idx = len(cur_sec["subapartados"]) - 1
                    seen_measure_in_leaf = False
                    handled_header = True

        if not handled_header and b_id == 3 and cur_sec is None and "DERECHOS FUNDAMENTALES" in raw_txt:
            cur_sec = get_or_create_sec("3.1", 3, "Derechos fundamentales y libertades públicas", pno)
            cur_sub_idx = None
            seen_measure_in_leaf = False
            continue
        if not handled_header and b_id == 5 and cur_sec is None:
            cur_sec = get_or_create_sec("5.1", 5, "La política exterior de España", pno)
            cur_sub_idx = None
            seen_measure_in_leaf = False

        if handled_header:
            continue

        # Subcabeceras cortas sin número (no terminan en punto ni coma)
        if (
            cur_sec is not None
            and not it["is_bullet"]
            and not it["is_num"]
            and len(raw_txt) <= 72
            and it["max_w"] < 920
            and not raw_txt.endswith((",", ";", ".", ":"))
        ):
            if not re.match(r"^(?:Se\s+|El PSOE|Por ello)", raw_txt):
                cur_sec["subapartados"].append({"titulo": limpiar_ocr(raw_txt), "intro": ""})
                cur_sub_idx = len(cur_sec["subapartados"]) - 1
                seen_measure_in_leaf = False
                continue

        if cur_sec is None:
            b = bloques[b_id - 1]
            b["intro"] = (b["intro"] + "\n\n" + limpiar_ocr(raw_txt)).strip()
            continue

        txt_limpio = limpiar_ocr(raw_txt)
        if not txt_limpio or len(txt_limpio) < 15:
            continue

        if (it["is_bullet"] or (it["is_num"] and not is_all_caps_sec)) and not SOLO_INTRO_RE.search(txt_limpio[-80:]):
            registrar_medida(txt_limpio, pno)
            seen_measure_in_leaf = True
        elif SOLO_INTRO_RE.search(txt_limpio) and len(txt_limpio) < 220:
            if cur_sub_idx is not None:
                prev_i = cur_sec["subapartados"][cur_sub_idx]["intro"]
                cur_sec["subapartados"][cur_sub_idx]["intro"] = (prev_i + "\n\n" + txt_limpio).strip()
            elif not seen_measure_in_leaf:
                cur_sec["intro"] = (cur_sec["intro"] + "\n\n" + txt_limpio).strip()
        elif PROPUESTA_RE.search(txt_limpio) or (seen_measure_in_leaf and len(txt_limpio) >= 45):
            registrar_medida(txt_limpio, pno)
            seen_measure_in_leaf = True
        else:
            if cur_sub_idx is not None and not seen_measure_in_leaf:
                prev_i = cur_sec["subapartados"][cur_sub_idx]["intro"]
                cur_sec["subapartados"][cur_sub_idx]["intro"] = (prev_i + "\n\n" + txt_limpio).strip()
            elif not seen_measure_in_leaf:
                cur_sec["intro"] = (cur_sec["intro"] + "\n\n" + txt_limpio).strip()
            else:
                registrar_medida(txt_limpio, pno)

    return {
        "id": "psoe",
        "partido": "Partido Socialista Obrero Español",
        "siglas": "PSOE",
        "color": "#e30613",
        "colorClaro": "#f4a3a8",
        "resultados": ["psoe"],
        "vacio": False,
        "programa": "Por el cambio",
        "subtitulo": "Programa electoral para las elecciones generales del 28 de octubre de 1982",
        "elecciones": "Elecciones generales · 28 de octubre de 1982",
        "pdf": "/programas/psoe-programa-28o-1982.pdf",
        "fuentePdf": FUENTE_PDF,
        "paginas": PAGINAS,
        "fechaPdf": "2006-04-05",
        "unidadMedida": "medida",
        "unidadMedidas": "medidas",
        "observaciones": [
            "El PDF oficial es un escaneo a dos columnas sin capa de texto (digitalizado el 2006-04-05). El texto procede de reconocimiento óptico de caracteres (OCR) sobre imágenes a 300 dpi.",
            f"El programa organiza cinco grandes bloques temáticos sin numeración correlativa global: aquí se extraen {len(medidas)} medidas y compromisos programáticos numerados del 1 al {len(medidas)} en {len(secciones)} apartados.",
        ],
        "presentacion": {"titulo": "Introducción", "texto": presentacion_texto},
        "cifras": cifras_globales,
        "plazos": plazos_globales,
        "ordenPlazos": list(dict.fromkeys(p["plazo"] for p in plazos_globales)),
        "verbos": [],
        "bloques": bloques,
        "secciones": secciones,
        "medidas": medidas,
    }


def main():
    if len(sys.argv) < 3:
        print("Uso: python scripts/extract_psoe_1982.py <pdf> <salida.json> [--depurar <volcado.txt>]")
        sys.exit(1)
    pdf_path, out_path = sys.argv[1], sys.argv[2]
    depurar = sys.argv[sys.argv.index("--depurar") + 1] if "--depurar" in sys.argv else None
    data = construir(pdf_path)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {out_path}: {len(data['bloques'])} bloques, {len(data['secciones'])} secciones, {len(data['medidas'])} medidas, {len(data['cifras'])} cifras, {len(data['plazos'])} plazos")
    if depurar:
        lines = ["=== PRESENTACION ===", data["presentacion"]["texto"], "\n=== SECCIONES ==="]
        for s in data["secciones"]:
            lines.append(f"  [{s['id']}] p.{s['pagina']} {s['titulo']} (subs={len(s['subapartados'])})")
        lines.append("\n=== MEDIDAS ===")
        for m in data["medidas"]:
            lines.append(f"#{m['n']} [B{m['bloque']} S{m['seccion']} p.{m['pagina']} cat={m['categoria']}] ({m['subapartado'] if m['subapartado'] is not None else '-'})")
            lines.append(f"  TIT: {m['titulo']}")
            lines.append(f"  TXT: {m['texto']}\n")
        Path(depurar).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
