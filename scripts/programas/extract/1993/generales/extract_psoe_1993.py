"""Extrae el programa del PSOE («El programa de la mayoría») para las elecciones generales del 6 de junio de 1993.

El PDF oficial (122 páginas) es un escaneo sin capa de texto a una columna por página
(con portadillas de capítulos, contraportadas y versos en blanco), leído con Windows OCR
(`es-ES`) a 300 dpi en `.cache/1993/psoe-ocr/d300/`:
- Páginas 1-3: cubierta, guarda en blanco e índice.
- Páginas 4-9: Manifiesto electoral (texto desde p. 5).
- Páginas 11-121: 20 capítulos temáticos precedidos de portadillas de bloque/capítulo.
- Página 122: contraportada.

Uso: python scripts/extract_psoe_1993.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
OCR_DIR = ROOT / ".cache" / "1993" / "psoe-ocr" / "d300"
PAGINAS = 122
FUENTE_PDF = "https://www.psoe.es/transparencia/informacion-politica-organizativa/programa/"

GUIONES_COMPUESTOS = (
    "socio-", "técnico-", "económico-", "político-", "agro-", "intra-", "inter-", "micro-",
    "macro-", "infra-", "anti-", "auto-", "semi-", "multi-", "re-", "co-", "sub-", "pre-",
    "extra-", "ultra-", "post-", "hidrológico-", "psico-", "físico-", "medio-", "corto-",
    "largo-", "árabe-", "este-", "sur-",
)

OCR_FIXES = [
    (r"(?<!\w)E[Il!](?!\w)", "El"),
    (r"(?<!\w)e[Il!](?!\w)", "el"),
    (r"\bIo\b(?=\s+(?:que|cual|más|posible|largo|contrario|referente|anterior)\b)", "lo"),
    (r"\b10 (?=(?:que|cual|más|hecho|largo|requiera|deseen|dedicaban|posible)\b)", "lo "),
    (r"\btas (?=(?:empresas|medidas|reformas|organizaciones|principales|zonas|prestaciones|campañas|iniciativas|cuencas|fuerzas|administraciones|pensiones|palabras|vías|comunidades|ciudades|escuelas|relaciones|profesiones|personas|condiciones|estructuras|actividades|aguas)\b)", "las "),
    (r"\b[tk]a (?=(?:economía|educación|sanidad|cultura|vivienda|sociedad|industria|política|calidad|investigación|formación|administración|participación|cooperación|seguridad|integración|creación|mejora|protección|reforma|ampliación|modernización|construcción|implantación|ley|comunidad|unión|ciudad|mujer)\b)", "la "),
    (r"\be['’]\s+", "el "),
    (r"\be\.g\.", "e. g."),
    (r"\bdemocratiza\s*[-]\s*doras\b", "democratizadoras"),
    (r"\bfami\\iares", "familiares"),
    (r"\bempleoj\b", "empleo,"),
    (r"\bempiem\b", "empleo,"),
    (r"\bSaciedades\b", "Sociedades"),
    (r"\bPIS\b", "PIB"),
    (r"\bATo\s+Nivel\b", "Alto Nivel"),
    (r"\bSEDA\b", "SIDA"),
    (r"\bGAIT\b", "GATT"),
    (r"\bConsewarlos\b", "Conservarlos"),
    (r"\bpanicipativa\b", "participativa"),
    (r"\bactud\b", "actual"),
    (r"\beon\b", "con"),
    (r"\bcorn[o0]\b", "como"),
    (r"\by\s+Ja\b", "y la"),
    (r"\b(?:en|de|por|a|con)\s+Ja\b", lambda m: m.group(0).replace("Ja", "la")),
    (r"\bintegracón\b", "integración"),
    (r"\bevalucación\b", "evaluación"),
    (r"\beducaüvos\b", "educativos"),
    (r"\blaborates\b", "laborales"),
    (r"\bsstemals\b", "sistemas"),
    (r"\bcoronial\b", "colonial"),
    (r"\bdesarrol['’]o\b", "desarrollo"),
    (r"\bdetinitivamente\b", "definitivamente"),
    (r"\bdeciarativamente\b", "declarativamente"),
    (r"\bFiniandia\b", "Finlandia"),
    (r"\bAustriaj\b", "Austria,"),
    (r"\bper[mn]itiendo\b", "permitiendo"),
    (r"\bProtecclón\b", "Protección"),
    (r"\bcreclmiento\b", "crecimiento"),
    (r"\bIndustria[;,]es\b", "industriales"),
    (r"\bindustria;es\b", "industriales"),
    (r"\bjuveni!es\b", "juveniles"),
    (r"\binvestigac\s*ión\b", "investigación"),
    (r"\b19971\b", "1997"),
    (r"\b[Il]\+Dy\b", "I+D y"),
    (r"\b[Il]\+DI\b", "I+D,"),
    (r"\bhitegradas\b", "integradas"),
    (r"\bITIjI\)ones\b", "millones"),
    (r"\bsodedad\b", "sociedad"),
    (r"\bpemite\b", "permite"),
    (r"\bpactos?\s+socia\]\b", "pacto social"),
    (r"\bágü\b", "ágil"),
    (r"\bperéonas\b", "personas"),
    (r"\binmigatorios\b", "inmigratorios"),
    (r"\bcaste41ano\b", "castellano"),
    (r"\b4a (?=(?:readmisión|ciudad|ley|política|reforma|seguridad|educación|sanidad|cultura|vida|sociedad|economía)\b)", "la "),
    (r",\s*:", ":"),
    (r"\.\s*:", ":"),
    (r"\s+([,.;:])", r"\1"),
    (r"[•●■▪]+\s*", ""),
    (r"^[-—]+\s*", ""),
    (r"\s{2,}", " "),
]

# (id, titulo, lema, pagina_pdf_inicio_cuerpo, pagina_portadilla, base_cat)
BLOQUES_META = [
    (1, "La economía y la industria", "Solidez y competitividad", 13, 12, "innovacion"),
    (2, "El empleo", "Objetivo prioritario", 19, 17, "empleo"),
    (3, "El impulso democrático", "Transparencia y proximidad de las instituciones", 25, 24, "democracia"),
    (4, "La educación", "Más educación y de más calidad para más españoles", 31, 29, "educacion"),
    (5, "Las infraestructuras", "Competitividad económica, cohesión social y territorial", 37, 35, "infraestructuras"),
    (6, "Los recursos naturales y el medio ambiente", "Por un desarrollo sostenible", 42, 40, "energia"),
    (7, "La agricultura, la pesca y el medio rural", "Más rentas y más desarrollo", 47, 45, "rural"),
    (8, "La sanidad", "Atención personalizada", 53, 52, "sanidad"),
    (9, "Las personas mayores, la familia y la infancia", "Impulsar su bienestar", 59, 57, "social"),
    (10, "Los consumidores", "Protección y normalización", 65, 63, "social"),
    (11, "Las mujeres", "Protagonistas de la sociedad", 71, 69, "social"),
    (12, "Los jóvenes", "Incorporemos todo su potencial", 75, 73, "familia"),
    (13, "Los inmigrantes", "Solidaridad e integración", 79, 77, "inmigracion"),
    (14, "La ciudad, la política del suelo y la vivienda", "Ordenar el crecimiento", 83, 81, "vivienda"),
    (15, "La cultura", "Un derecho", 87, 85, "identidad"),
    (16, "La seguridad ciudadana", "Libertad y seguridad", 93, 91, "seguridad"),
    (17, "La droga", "Todos contra la droga", 97, 95, "seguridad"),
    (18, "El estado de las autonomías", "Un compromiso de convivencia constructiva y solidaria", 102, 101, "territorio"),
    (19, "Las administraciones públicas", "Servicios de calidad para los ciudadanos", 109, 107, "administracion"),
    (20, "La política exterior", "Los derechos humanos, la paz y la cooperación", 116, 114, "exterior"),
]

# Páginas de portadilla, índice, en blanco o cubierta que no son cuerpo de capítulo
NON_BODY_PAGES = {
    1, 2, 3, 4, 10, 11, 12, 17, 18, 22, 23, 24, 28, 29, 30, 35, 36, 40, 41,
    45, 46, 50, 51, 52, 56, 57, 58, 62, 63, 64, 66, 67, 68, 69, 70, 73, 74,
    77, 78, 80, 81, 82, 85, 86, 89, 90, 91, 92, 94, 95, 96, 98, 99, 100, 101,
    105, 106, 107, 108, 112, 113, 114, 115, 122,
}


def bloque_de_pagina(pno: int) -> int:
    for bid, _, _, body_p, _, _ in reversed(BLOQUES_META):
        if pno >= body_p:
            return bid
    return 1


def limpiar_ocr(texto: str) -> str:
    for pat, rep in OCR_FIXES:
        texto = re.sub(pat, rep, texto)
    texto = re.sub(r"[ \t]+", " ", texto).strip()
    if texto.endswith(","):
        texto = texto[:-1] + "."
    return texto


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


def titulo_desde_texto(txt: str) -> str:
    primera = re.split(r"(?<=[.?!])\s+", txt, maxsplit=1)[0].strip()
    if 12 <= len(primera) <= 105:
        return primera.rstrip(".")
    palabras = txt.split()
    out: list[str] = []
    for p in palabras:
        if len(" ".join(out + [p])) > 92:
            break
        out.append(p)
    res = " ".join(out).rstrip(",;:. ")
    return res if res else txt[:90]


def cargar_paginas(page_nums: list[int]) -> list[dict]:
    rows = []
    for pno in page_nums:
        jf = OCR_DIR / f"p{pno:03d}.json"
        if not jf.exists():
            continue
        raw = json.loads(jf.read_text(encoding="utf-8"))
        lines = raw if isinstance(raw, list) else raw.get("lines", [])
        # Filtrar cabecera "PSOE" arriba y números de página abajo
        cleaned = []
        for ln in lines:
            t = ln["t"].strip()
            if not t:
                continue
            if ln["y0"] < 420 and re.match(r"^(?:PSOE|P\.S\.O\.E\.|\d{1,3})$", t, re.I):
                continue
            if ln["y0"] > 3120 and len(t) <= 6:
                continue
            cleaned.append(ln)
        if not cleaned:
            continue
        cleaned.sort(key=lambda l: (round(l["y0"] / 15), l["x0"]))
        # Margen izquierdo base y derecho máximo de esa página
        xs = sorted(ln["x0"] for ln in cleaned if (ln["x1"] - ln["x0"]) > 200)
        x_base = xs[0] if xs else 250
        x_max = max((ln["x1"] for ln in cleaned), default=2100)
        for ln in cleaned:
            rows.append({
                "pagina": pno,
                "t": ln["t"].strip(),
                "x0": ln["x0"],
                "y0": ln["y0"],
                "x1": ln["x1"],
                "y1": ln["y1"],
                "x_base": x_base,
                "x_max": x_max,
            })
    return rows


def construir(pdf_path: str) -> dict:
    doc = fitz.open(pdf_path)
    assert len(doc) == PAGINAS, f"Esperadas {PAGINAS} páginas, hay {len(doc)}"

    # Presentación: Manifiesto electoral (pp. 5-9)
    intro_rows = cargar_paginas(list(range(5, 10)))
    intro_paras: list[list[str]] = []
    cur_p: list[str] = []
    prev = None
    for r in intro_rows:
        same = prev is not None and prev["pagina"] == r["pagina"]
        dy = (r["y0"] - prev["y0"]) if same else 999
        prev_ended = prev is not None and prev["t"].rstrip().endswith((".", "!", "?", ":"))
        prev_short = prev is not None and (prev["x1"] - prev["x_base"]) < 1550
        is_rom = bool(re.match(r"^(?:[IVX]+\.\s|[1-6][.,]\s)", r["t"]))
        if cur_p and (is_rom or (same and dy >= 65) or (same and prev_ended and prev_short)):
            intro_paras.append(cur_p)
            cur_p = [r["t"]]
        else:
            cur_p.append(r["t"])
        prev = r
    if cur_p:
        intro_paras.append(cur_p)
    presentacion_texto = "\n\n".join(limpiar_ocr(unir_lineas_raw(p)) for p in intro_paras)

    bloques = [
        {"id": bid, "titulo": tit, "lema": lema, "cita": "", "intro": "", "pagina": port}
        for bid, tit, lema, _, port, _ in BLOQUES_META
    ]

    body_pages = [p for p in range(13, 122) if p not in NON_BODY_PAGES]
    body_rows = cargar_paginas(body_pages)

    items: list[dict] = []
    cur: dict | None = None

    def flush():
        nonlocal cur
        if cur is None:
            return
        if cur["kind"] == "dash" and cur.get("subs"):
            main_txt = unir_lineas_raw(cur["lineas"])
            sub_txts = [unir_lineas_raw(s) for s in cur["subs"] if s]
            main_clean = re.sub(r"^[-—]+\s*", "", main_txt).strip()
            subs_clean = [re.sub(r"^[•●■▪\-—]+\s*", "", st).strip().rstrip(".,;") for st in sub_txts]
            subs_clean = [s for s in subs_clean if s]
            if subs_clean:
                if main_clean.endswith(":"):
                    txt = f"{main_clean} {'; '.join(subs_clean)}."
                else:
                    txt = f"{main_clean.rstrip('.')} : {'; '.join(subs_clean)}.".replace(" :", ":")
            else:
                txt = main_clean
            items.append({**cur, "texto": txt})
        else:
            txt = unir_lineas_raw(cur["lineas"])
            if txt:
                items.append({**cur, "texto": txt})
        cur = None

    prev = None
    for idx, r in enumerate(body_rows):
        pno = r["pagina"]
        b_id = bloque_de_pagina(pno)
        t = r["t"]
        same = prev is not None and prev["pagina"] == pno
        dy = (r["y0"] - prev["y0"]) if same else 999
        width = r["x1"] - r["x0"]
        x_rel = r["x0"] - r["x_base"]

        is_dash = bool(re.match(r"^[-—]\s+", t)) and x_rel < 25
        is_dot = bool(re.match(r"^[•●■▪]\s+", t))
        # A veces OCR omite '-' en un sub-bullet o en un bullet
        prev_ended = prev is not None and prev["t"].rstrip().endswith((".", ":", "!", "?", ",", ";"))
        prev_period = prev is not None and prev["t"].rstrip().endswith((".", ":", "!", "?", ";"))
        # En una sola columna, una línea que acaba > 240 px antes del margen derecho (y cierra o OCR confundió '.' por ',') indica fin de párrafo
        prev_short_margin = prev is not None and (prev["x_max"] - prev["x1"]) > 240
        prev_para_end = prev is not None and prev_short_margin and (prev_period or (prev["t"].rstrip().endswith(",") and (prev["x_max"] - prev["x1"]) > 320))
        prev_short = prev is not None and (prev["x1"] - prev["x_base"]) < 1550
        is_gap = same and dy >= 68
        next_r = body_rows[idx + 1] if idx + 1 < len(body_rows) else None
        next_same = next_r is not None and next_r["pagina"] == pno
        dy_next = (next_r["y0"] - r["y0"]) if next_same else 999

        # Detectar encabezados ALL CAPS (como EL PARLAMENTO, LAS COMUNIDADES AUTONOMAS)
        alpha_chars = [c for c in t if c.isalpha()]
        is_allcaps = bool(alpha_chars) and sum(1 for c in alpha_chars if c.isupper()) / len(alpha_chars) >= 0.85 and len(t) <= 68 and not is_dash and not is_dot

        # Detectar subtítulos en negrita (una o dos líneas, sin guión, con hueco previo o inicio de página)
        is_subhead_start = (
            not is_dash
            and not is_dot
            and not is_allcaps
            and x_rel < 25
            and (is_gap or not same)
            and 6 <= len(t) <= 82
            and width < 1680
            and re.match(r"^[A-ZÁÉÍÓÚÑ]", t)
            and (
                (dy_next >= 55 and t.rstrip().endswith("."))
                or (not t.rstrip().endswith((".", ",", ";", ":")) and dy_next < 55 and next_same and next_r["x0"] - next_r["x_base"] < 25 and not re.match(r"^[-—•]", next_r["t"]))
                or (dy_next >= 55 and not t.rstrip().endswith((",", ";", ":")))
            )
        )
        # Evitar falsos positivos: frases introductorias terminadas en ':' o líneas de cierre de párrafo previo
        if t.rstrip().endswith(":") or re.search(r"\b(?:proponemos|objetivos|líneas|acciones|medidas|extremos|siguientes)\b", t, re.I) and len(t) < 60:
            is_subhead_start = False

        # Continuación de un subtítulo de 2 líneas
        if cur is not None and cur["kind"] == "head" and same and dy < 55 and not cur["lineas"][-1].rstrip().endswith(".") and width < 1600 and len(t) <= 75 and not is_dash and not is_dot:
            cur["lineas"].append(t)
            prev = r
            continue

        if is_allcaps or is_subhead_start:
            flush()
            cur = {"pagina": pno, "bloque": b_id, "lineas": [t], "subs": [], "kind": "head"}
            prev = r
            continue

        if cur is not None and cur["kind"] == "head":
            flush()

        # Si estamos dentro de un bullet '-' y llega un sub-bullet '•'
        if is_dot:
            if cur is not None and cur["kind"] == "dash":
                cur["subs"].append([t])
            else:
                flush()
                cur = {"pagina": pno, "bloque": b_id, "lineas": [t], "subs": [], "kind": "dot"}
            prev = r
            continue

        if is_dash:
            flush()
            cur = {"pagina": pno, "bloque": b_id, "lineas": [t], "subs": [], "kind": "dash"}
            prev = r
            continue

        # Continuación de sub-bullet '•' o de bullet '-'
        if cur is not None and cur["kind"] == "dash":
            if cur["subs"]:
                # Nueva línea sin '•' tras cierre de sub-bullet y sin sangría de sub-bullet -> fin de bloque dash
                if is_gap or (prev_para_end and x_rel < 55 and re.match(r"^[A-ZÁÉÍÓÚÑ]", t)):
                    flush()
                    cur = {"pagina": pno, "bloque": b_id, "lineas": [t], "subs": [], "kind": "para"}
                else:
                    cur["subs"][-1].append(t)
                prev = r
                continue
            elif x_rel >= 25 or (same and dy < 56 and not prev_para_end):
                cur["lineas"].append(t)
                prev = r
                continue
            else:
                flush()

        if cur is not None and cur["kind"] == "dot" and (x_rel >= 25 or (same and dy < 56 and not prev_para_end)):
            cur["lineas"].append(t)
            prev = r
            continue

        # Párrafo normal: detectar inicio nuevo
        new_para = (
            cur is None
            or cur["kind"] in ("dash", "dot")
            or is_gap
            or (same and prev_para_end)
            or (not same and prev_para_end)
        )
        if new_para:
            flush()
            cur = {"pagina": pno, "bloque": b_id, "lineas": [t], "subs": [], "kind": "para"}
        else:
            cur["lineas"].append(t)
        prev = r
    flush()

    secciones: list[dict] = []
    medidas: list[dict] = []
    sec_counts = {bid: 0 for bid, *_ in BLOQUES_META}
    n_counter = 0
    cur_bloque = 1
    cur_sec: dict | None = None
    seen_measure = False

    def new_sec(b_id: int, tit: str, pno: int) -> dict:
        sec_counts[b_id] += 1
        sid = f"{b_id}.{sec_counts[b_id]}"
        s = {"id": sid, "bloque": b_id, "titulo": tit, "tituloFrase": tit, "intro": "", "pagina": pno, "subapartados": []}
        secciones.append(s)
        return s

    PROPUESTA_RE = re.compile(
        r"\b(?:se\s+(?:creará|crearán|fomentará|potenciará|establecerá|establecerán|modificará|ampliará|impulsará|desarrollará|desarrollarán|adoptará|aplicará|facilitará|reforzará|regulará|modernizará|revisará|mejorará|dotará|mantendrá|promoverá|garantizará|asegurará|implantará|destinará|incrementará|reducirá|priorizará|realizará|elaborará|reformará|propondrá|presentará|promulgará|aprobará|iniciará|extenderá|profundizará|culminará|completará|consolidará|acometerá|proseguirá|apoyará|defenderá|limitará|simplificará)|(?:impulsaremos|fomentaremos|desarrollaremos|potenciaremos|estableceremos|crearemos|garantizaremos|aseguraremos|aplicaremos|apoyaremos|promoveremos|reformaremos|proponemos|nos proponemos|mantendremos|abordaremos|seguiremos|ampliaremos|profundizaremos|continuaremos|facilitaremos|proseguiremos|favoreceremos|intensificaremos|defenderemos|atenderemos|mejoraremos|agilizaremos|perfeccionaremos|elaboraremos|remitiremos|constituiremos|introduciremos|culminaremos|concertaremos|reduciremos|incrementaremos|extenderemos|modernizaremos|regularemos|adaptaremos|protegeremos))\b",
        re.I,
    )
    SOLO_INTRO_RE = re.compile(
        r"(?:las siguientes|siguientes medidas|siguientes líneas|siguientes acciones|siguientes objetivos|siguientes reformas|siguientes iniciativas|siguientes actuaciones|siguientes criterios|siguientes ámbitos|siguientes compromisos|siguientes extremos|nos proponemos|proponemos|vamos a|para ello|en concreto|en este campo|ejes de actuación|líneas de acción|tres ejes|cinco metas|dos objetivos):\s*$|:\s*$",
        re.I,
    )

    def cat_de(b_id: int, txt: str) -> str:
        tl = txt.lower()
        base = BLOQUES_META[b_id - 1][5]
        if b_id == 1:
            if any(k in tl for k in ("tribut", "fiscal", "impuesto", "sociedades", "iae", "irpf", "iva", "hacienda", "fraude", "presupuest", "déficit público")):
                return "fiscalidad"
            if any(k in tl for k in ("energía", "energét", "eléctric", "nuclear", "carbón", "gas natural", "petrol", "cogeneración", "renovable")):
                return "energia"
            if any(k in tl for k in ("empleo", "pacto social", "salario")):
                return "empleo"
            if any(k in tl for k in ("turismo", "turístic")):
                return "rural"
        elif b_id == 3:
            if any(k in tl for k in ("juzgad", "judicial", "código penal", "fiscal", "delincuenc", "consejo del poder", "consejo general del poder", "penitenci", "proceso civil", "proceso penal", "jurado")):
                return "justicia"
            if any(k in tl for k in ("administraci", "ong", "organizaciones no gubernamentales")):
                return "administracion"
        elif b_id == 4:
            if any(k in tl for k in ("i+d", "tecnolog", "csic", "investigación", "laboratorio")):
                return "innovacion"
            if any(k in tl for k in ("deport", "olímpic", "ado", "federacion")):
                return "identidad"
        elif b_id == 5:
            if any(k in tl for k in ("telecomunic", "teléfono", "correos", "postal", "hispasat", "telegraf")):
                return "innovacion"
        elif b_id == 6:
            if any(k in tl for k in ("agua", "hidráulic", "cuenca", "regadío", "desalaci", "embalse", "inundacion")):
                return "infraestructuras"
            if any(k in tl for k in ("forestal", "reforestar", "incendio", "monte", "vías pecuarias", "parque nacional", "especies")):
                return "rural"
        elif b_id == 9:
            if any(k in tl for k in ("niño", "infancia", "adopción", "menor", "maternidad", "orfandad")):
                return "familia"
        elif b_id == 11:
            if any(k in tl for k in ("empleo", "ocupación", "salar", "trabajo", "autoempleo")):
                return "empleo"
            if any(k in tl for k in ("violencia", "malos tratos", "fuerzas de seguridad", "agresión")):
                return "seguridad"
            if any(k in tl for k in ("salud", "menopausia", "cáncer")):
                return "sanidad"
        elif b_id == 12:
            if any(k in tl for k in ("empleo", "contrato", "aprendizaje", "escuelas-taller", "formación profesional")):
                return "empleo"
            if any(k in tl for k in ("vivienda", "alquiler")):
                return "vivienda"
            if any(k in tl for k in ("salud", "sida", "alcohol", "tabaquismo")):
                return "sanidad"
        elif b_id == 16:
            if any(k in tl for k in ("protección civil", "emergenc", "catástrof")):
                return "emergencias"
        elif b_id == 17:
            if any(k in tl for k in ("tratamiento", "terapéut", "toxicómano", "drogodepend", "desintoxicac", "reinserción")):
                return "sanidad"
        elif b_id == 19:
            if any(k in tl for k in ("bilingüe", "lengua oficial", "comunidades autónomas", "autonómic")):
                return "territorio"
        elif b_id == 20:
            if any(k in tl for k in ("defensa", "fuerzas armadas", "alianza atlántica", "otan", "mantenimiento de la paz", "militar")):
                return "defensa"
        return base

    CIFRAS_PAT = [
        (r"5%\s+del\s+PIB", "5 % del PIB", "inversión pública", "mantenimiento de la inversión pública en el 5 % del PIB"),
        (r"500\.000\s+millones\s+de\s+pesetas", "500.000 M pts", "formación profesional", "Plan Nacional de Formación e Inserción Profesional en el cuatrienio"),
        (r"3\.000\s+kilómetros", "3.000 km", "vías ferroviarias", "modernización, desdoblamiento y electrificación de vías ferroviarias"),
        (r"50\.000\s+millones\s+de\s+pesetas", "50.000 M pts", "Correos", "reforma y construcción de más de 1.000 centros postales"),
        (r"30\.000\s+millones\s+de\s+pesetas", "30.000 M pts", "Correos", "mecanización e informatización de procesos postales"),
        (r"400\.000\s+(?:hectáreas|Has)", "400.000 ha", "regadíos", "modernización de regadíos históricos y ahorro de 1.200 hm³ anuales"),
        (r"1\.000\.000\s+de\s+Has", "1.000.000 ha", "reforestación", "reforestación prevista en el Plan 1993-1997"),
        (r"350\s+centros\s+de\s+salud", "350 centros", "atención primaria", "construcción de 350 nuevos centros de salud"),
        (r"40\.000\s+nuevos\s+mayores", "40.000 mayores", "ayuda a domicilio", "incorporación al programa de ayuda a domicilio"),
        (r"500\.000\s+familias", "500.000 familias", "vivienda", "Plan de Vivienda 1996-1999 para familias y jóvenes"),
        (r"150\s+centros", "150 centros", "atención a drogodependencias", "ampliación de la red de tratamiento ambulatorio y centros de día"),
        (r"0,7%\s+del\s+PIB", "0,7 % del PIB", "cooperación al desarrollo", "objetivo de Ayuda Oficial al Desarrollo recomendado por la ONU"),
        (r"30\s+alumnos|de\s+30\b", "30 alumnos", "ratio por aula", "número máximo de alumnos por aula en ESO"),
    ]

    cifras_globales = []
    plazos_globales = []

    for it in items:
        b_id = it["bloque"]
        pno = it["pagina"]
        raw_txt = it["texto"].strip()

        if b_id != cur_bloque:
            cur_bloque = b_id
            cur_sec = None
            seen_measure = False

        if it["kind"] == "head":
            tit_sec = limpiar_ocr(raw_txt).rstrip(".:")
            cur_sec = new_sec(b_id, tit_sec, pno)
            seen_measure = False
            continue

        if cur_sec is None:
            cur_sec = new_sec(b_id, BLOQUES_META[b_id - 1][1], pno)
            seen_measure = False

        txt_limpio = limpiar_ocr(raw_txt)
        if not txt_limpio or len(txt_limpio) < 18:
            continue

        if it["kind"] in ("dash", "dot") and not SOLO_INTRO_RE.search(txt_limpio):
            is_meas = True
        elif SOLO_INTRO_RE.search(txt_limpio) and len(txt_limpio) < 260:
            is_meas = False
        elif PROPUESTA_RE.search(txt_limpio) or (seen_measure and len(txt_limpio) >= 110):
            is_meas = True
        else:
            is_meas = False

        if is_meas:
            seen_measure = True
            n_counter += 1
            tit = titulo_desde_texto(txt_limpio)
            cat = cat_de(b_id, txt_limpio)
            cifras = []
            for pat, val, unit, desc in CIFRAS_PAT:
                mc = re.search(pat, txt_limpio, re.I)
                if mc:
                    ctx = mc.group(0)
                    if ctx not in cifras:
                        cifras.append(ctx)
                        cifras_globales.append({"valor": val, "unidad": unit, "texto": desc, "contexto": ctx, "medida": n_counter})
            plazo = None
            tl = txt_limpio.lower()
            for p_pat, p_lbl in [
                (r"próxima legislatura|próximos cuatro años|final de la legislatura|durante la legislatura|1993-1997|1994-99|1996-1999", "Legislatura / Plan plurianual"),
                (r"antes del año 2000|antes del 2005|en 1996|en 1997", "Horizonte 1996-2005"),
                (r"inmediata|inmediatamente|urgencia|urgente|en e[il] día|plazo máximo de (?:24 horas|30 días|2 días)|menos de tres semanas", "Inmediata / Plazo fijado"),
                (r"progresivamente|paulatina|a medio plazo", "Progresivo / medio plazo"),
            ]:
                if re.search(p_pat, tl):
                    plazo = p_lbl
                    plazos_globales.append({"plazo": p_lbl, "texto": tit, "medida": n_counter})
                    break
            deroga = None
            if "derog" in tl:
                md = re.search(r"derog\w+\s+(?:de(?:l| la)?\s+)?([^,.;]{5,65})", txt_limpio, re.I)
                if md:
                    deroga = md.group(1).strip()

            busq = f"{tit}\n{txt_limpio}"
            medidas.append({
                "n": n_counter,
                "bloque": b_id,
                "seccion": cur_sec["id"],
                "pagina": pno,
                "subapartado": None,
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
        elif not seen_measure:
            cur_sec["intro"] = (cur_sec["intro"] + "\n\n" + txt_limpio).strip()

    secs_con_medidas = {m["seccion"] for m in medidas}
    secciones = [s for s in secciones if s["id"] in secs_con_medidas]

    return {
        "id": "psoe",
        "partido": "Partido Socialista Obrero Español",
        "siglas": "PSOE",
        "color": "#e30613",
        "colorClaro": "#f4a3a8",
        "resultados": ["psoe"],
        "vacio": False,
        "programa": "El programa de la mayoría",
        "subtitulo": "Programa electoral para las elecciones generales del 6 de junio de 1993",
        "elecciones": "Elecciones generales · 6 de junio de 1993",
        "pdf": "/programas/psoe-programa-6j-1993.pdf",
        "fuentePdf": FUENTE_PDF,
        "paginas": PAGINAS,
        "fechaPdf": "2006-04-05",
        "unidadMedida": "medida",
        "unidadMedidas": "medidas",
        "observaciones": [
            "El PDF oficial es un documento escaneado sin capa de texto de 122 páginas a una columna (digitalizado el 2006-04-05), incluyendo portadillas de capítulo y versos en blanco. El texto procede de Windows OCR sobre imágenes a 300 dpi.",
            f"Tras el Manifiesto Electoral inicial (págs. 5-9), el programa se divide en 20 capítulos temáticos agrupados en 9 áreas generales: aquí se extraen {len(medidas)} medidas y compromisos programáticos numerados del 1 al {len(medidas)}.",
        ],
        "presentacion": {"titulo": "Manifiesto electoral", "texto": presentacion_texto},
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
        print("Uso: python scripts/extract_psoe_1993.py <pdf> <salida.json> [--depurar <volcado.txt>]")
        sys.exit(1)
    pdf_path, out_path = sys.argv[1], sys.argv[2]
    depurar = sys.argv[sys.argv.index("--depurar") + 1] if "--depurar" in sys.argv else None
    data = construir(pdf_path)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {out_path}: {len(data['bloques'])} bloques, {len(data['secciones'])} secciones, {len(data['medidas'])} medidas, {len(data['cifras'])} cifras, {len(data['plazos'])} plazos")
    if depurar:
        lines = ["=== PRESENTACION ===", data["presentacion"]["texto"], "\n=== BLOQUES ==="]
        for b in data["bloques"]:
            lines.append(f"  B{b['id']} p.{b['pagina']} {b['titulo']} — {b['lema']}")
        lines.append("\n=== MEDIDAS ===")
        for m in data["medidas"]:
            lines.append(f"#{m['n']} [B{m['bloque']} S{m['seccion']} p.{m['pagina']} cat={m['categoria']}]")
            lines.append(f"  TIT: {m['titulo']}")
            lines.append(f"  TXT: {m['texto']}\n")
        Path(depurar).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
