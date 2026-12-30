"""Extrae el programa del PSOE («Por buen camino») para las elecciones generales del 22 de junio de 1986.

El PDF oficial (118 páginas) es un escaneo sin capa de texto a dos columnas, procesado mediante
pretratamiento de imagen (escala a 2200 px, dilatación mínima y desenfoque suave) y Windows OCR
(`es-ES`) en `.cache/1986/psoe-ocr/d300_prep/`:
- Páginas 1-2: portada y contraportada iniciales.
- Páginas 3-7: índice general.
- Páginas 8-17: Introducción.
- Páginas 18-115: Capítulos I a IX (bloques temáticos).
- Páginas 116-118: Epílogo (X).

Uso: python scripts/extract_psoe_1986.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
OCR_DIR = ROOT / ".cache" / "1986" / "psoe-ocr" / "d300_prep"
PAGINAS = 118
FUENTE_PDF = "https://www.psoe.es/transparencia/informacion-politica-organizativa/programa/"

GUIONES_COMPUESTOS = (
    "socio-", "técnico-", "económico-", "político-", "agro-", "intra-", "inter-", "micro-", "macro-", "infra-", "anti-", "auto-", "semi-", "multi-", "re-", "co-", "sub-", "pre-", "extra-", "ultra-", "post-",
)

RAW_LINE_FIXES = [
    (r"^1\s+1,\s+Crecimiento", "1.2.1. Crecimiento"),
    (r"^1\.12\.\s+La adaptaci", "1.1.2. La adaptaci"),
    (r"^3\s+42\.\s+Pesca", "3.4.2. Pesca"),
    (r"^3,5\.", "3.5."),
    (r"^4\.6,", "4.6."),
    (r"^4\.9,", "4.9."),
    (r"^4\.11\s*,", "4.11."),
    (r"^4,13,", "4.13."),
    (r"^4,14,", "4.14."),
    (r"^8\.2,", "8.2."),
    (r"^9,2,", "9.2."),
    (r"^94\.\s+POLITICA", "9.4. POLITICA"),
    (r"^9\.6,", "9.6."),
    (r"^8\.\s+CONSUMO", "4.8. CONSUMO"),
    (r"^SERVICIOS SOCIALES$", "4.7. SERVICIOS SOCIALES"),
    (r"^FINANCIACION DE LOS ENTES", "8.3. FINANCIACION DE LOS ENTES"),
    (r"^LA COOPERACION INTERNACIONAL", "9.5. LA COOPERACION INTERNACIONAL"),
    (r"^RELACIONES CON$", "9.3. RELACIONES CON"),
    (r"^INFRAESTRUCTURAS:", "3.6. INFRAESTRUCTURAS:"),
    (r"^CONSOLIDACION DE LAS$", "7.1. CONSOLIDACION DE LAS"),
    (r"^LA CONSOLIDACION$", "8.1. LA CONSOLIDACION"),
    (r"^INSTRUMENTOS DE LA$", "2.4. INSTRUMENTOS DE LA"),
    (r"^6,3\.", "6.3."),
    (r"^EL AVANCE TECNOLOGICO$", "2.1. EL AVANCE TECNOLOGICO"),
    (r"^EL PAPEL DEL SECTOR$", "2.2. EL PAPEL DEL SECTOR"),
    (r"^UN SISTEMA PENAL MAS", "6.2. UN SISTEMA PENAL MAS"),
    (r"^[-—]*rr\s+", "— "),
    (r"^-m,\s+", "— "),
    (r"^1,\s+", "1. "),
    (r"^5,\s+", "5. "),
    (r"^9-\s+", "9. "),
    (r"^1\.0\s+Vinculaci", "1. Vinculaci"),
]

OCR_FIXES = [
    (r"\bEI\b", "El"),
    (r"\beI\b", "el"),
    (r"\bEf\b", "El"),
    (r"\bEt\b", "El"),
    (r"\b10 (?=(?:es|que|cual|referente|contrario|más|eran|demás|anterior|suficiente|que)\b)", "lo "),
    (r"\btos\b", "los"),
    (r"\bios\b", "los"),
    (r"\beE\b", "el"),
    (r"\baE\b", "al"),
    (r"\bdet\b", "del"),
    (r"\bdef\b", "del"),
    (r"\bpor ia\b", "por la"),
    (r"\bcon ia\b", "con la"),
    (r"\ben ia\b", "en la"),
    (r"\bde ia\b", "de la"),
    (r"\ba ia\b", "a la"),
    (r"\bque ia\b", "que la"),
    (r"\bcorno\b", "como"),
    (r"\becan[oó]m\w*", lambda m: m.group(0).replace("a", "o")),
    (r"\bpolft\w*", lambda m: m.group(0).replace("ft", "ít")),
    (r"\bpoiít\w*", lambda m: m.group(0).replace("oi", "ol")),
    (r"\bpais\b", "país"),
    (r"\bpaises\b", "países"),
    (r"\brea-\s*cayese\b", "recayese"),
    (r"\bsacríticios\b", "sacrificios"),
    (r"\bmodemiza\w*", lambda m: m.group(0).replace("dem", "dern")),
    (r"\bposlbllidades\b", "posibilidades"),
    (r"\bflscalldad\b", "fiscalidad"),
    (r"\bcompetitividadl\b", "competitividad,"),
    (r"\bexteriorl\b", "exterior;"),
    (r"\bdesarr[o0]l{1,2}ar\b", "desarrollar"),
    (r"\bcrecirniento\b", "crecimiento"),
    (r"\brequt\w*", "requiere"),
    (r"\bmayoria\b", "mayoría"),
    (r"\bEspafia\b", "España"),
    (r"\baftos\b", "años"),
    (r"\b\.\.\s*—", "—"),
    (r"(\w)-\s+([a-záéíóúñ])", r"\1\2"),
    (r"\bJa situaci[oó]n\b", "la situación"),
    (r"\bpor SI\.\)\s*pertenencia", "por su pertenencia"),
    (r"\bextinta\s+UMD\b", "extinta UMD"),
    (r"\bsos,\s*tenida\b", "sostenida"),
    (r"\bespecifleos\b", "específicos"),
    (r"\bals\s+coholismo\b", "alcoholismo"),
    (r"\bnuolear\b", "nuclear"),
    (r"\btecnol[oó]\s+gico\b", "tecnológico"),
    (r"\bun\s+cance\b", "un alcance"),
    (r"\becon[oó]\s+mica\b", "económica"),
    (r"\becon[oó]\s+micos\b", "económicos"),
    (r"\bequillíbrlos\s+bá\s*slcos\b", "equilibrios básicos"),
    (r"\bSe potenciará el autoabasteclm\s*Se potenciará el autoabasteclm\s*miento\b", "Se potenciará el autoabastecimiento"),
    (r"\bautoabasteclm\s*miento\b", "autoabastecimiento"),
    (r"\buniver\s*sita\s+rias\b", "universitarias"),
    (r"\baisiamiento\b", "aislamiento"),
    (r"\bconstat\b", "constata"),
    (r"\bpalees\b", "países"),
    (r"[•●■▪]+\s*", ""),
    (r"^[-—]+\s*", ""),
    (r"^(?:\d{1,2})[.,]\s+(?=[A-ZÁÉÍÓÚÑ])", ""),
    (r"^[a-z]\)\s+", ""),
    (r"\s+([,.;:])", r"\1"),
    (r" {2,}", " "),
]

BLOQUES_META = [
    (1, "Crecimiento económico y concertación social: más prosperidad y empleo", 18),
    (2, "Las nuevas tecnologías al servicio de la sociedad", 28),
    (3, "Reforma y renovación de la economía", 36),
    (4, "Una sociedad más justa: redistribución de la renta y calidad de vida", 58),
    (5, "Dos colectivos prioritarios: mujer y juventud", 79),
    (6, "Seguridad para proteger la libertad", 87),
    (7, "Una Administración moderna", 92),
    (8, "La consolidación del Estado de las Autonomías: coordinación y cooperación de las Administraciones Públicas", 101),
    (9, "Paz, seguridad y cooperación internacional: el fortalecimiento de la posición de España en el mundo", 107),
]

SECCIONES_OFICIALES = {
    "1.1": (1, "Retos de la economía española", "empleo"),
    "1.2": (1, "La política económica en la próxima legislatura", "empleo"),
    "1.3": (1, "La concertación social y la democracia industrial", "empleo"),
    "2.1": (2, "El avance tecnológico", "innovacion"),
    "2.2": (2, "El papel del sector público y de los agentes económicos y sociales", "innovacion"),
    "2.3": (2, "Líneas generales de actuación", "innovacion"),
    "2.4": (2, "Instrumentos de la política de progreso tecnológico", "innovacion"),
    "3.1": (3, "Política industrial", "innovacion"),
    "3.2": (3, "Economía social", "empleo"),
    "3.3": (3, "Empresa pública", "administracion"),
    "3.4": (3, "Agricultura y pesca", "rural"),
    "3.5": (3, "Política energética", "energia"),
    "3.6": (3, "Infraestructuras: Obras Públicas, Transportes y Comunicaciones", "infraestructuras"),
    "3.7": (3, "Turismo", "rural"),
    "3.8": (3, "Sistema financiero", "fiscalidad"),
    "4.1": (4, "Educación, Universidad y política científica", "educacion"),
    "4.2": (4, "Vivienda", "vivienda"),
    "4.3": (4, "La sanidad y la protección de la salud", "sanidad"),
    "4.4": (4, "Salud laboral", "empleo"),
    "4.5": (4, "Pensiones", "social"),
    "4.6": (4, "Cobertura del desempleo", "empleo"),
    "4.7": (4, "Servicios sociales", "social"),
    "4.8": (4, "Consumo", "social"),
    "4.9": (4, "Medio ambiente", "energia"),
    "4.10": (4, "Costas", "territorio"),
    "4.11": (4, "Seguridad vial", "seguridad"),
    "4.12": (4, "Protección civil", "emergencias"),
    "4.13": (4, "Cultura", "identidad"),
    "4.14": (4, "Deportes", "social"),
    "4.15": (4, "Migraciones", "inmigracion"),
    "4.16": (4, "Política de desarrollo territorial", "territorio"),
    "5.1": (5, "Mujer", "social"),
    "5.2": (5, "Juventud", "familia"),
    "6.1": (6, "Desarrollo del nuevo modelo policial", "seguridad"),
    "6.2": (6, "Un sistema penal más eficaz", "justicia"),
    "6.3": (6, "Continuar la lucha contra el terrorismo", "seguridad"),
    "6.4": (6, "La persecución del tráfico de drogas", "seguridad"),
    "6.5": (6, "La cooperación internacional contra la criminalidad", "justicia"),
    "7.1": (7, "Consolidación de las reformas emprendidas", "administracion"),
    "7.2": (7, "Adaptación a Europa y a los nuevos instrumentos de gestión", "administracion"),
    "7.3": (7, "Los servicios al ciudadano como objetivo esencial de la modernización administrativa", "administracion"),
    "8.1": (8, "La consolidación institucional del Estado de las Autonomías", "territorio"),
    "8.2": (8, "La coordinación y la cooperación entre las Administraciones Públicas", "territorio"),
    "8.3": (8, "Financiación de los entes territoriales", "fiscalidad"),
    "9.1": (9, "La política de paz y seguridad", "defensa"),
    "9.2": (9, "La construcción de la unidad europea", "exterior"),
    "9.3": (9, "Relaciones con Iberoamérica", "exterior"),
    "9.4": (9, "Política mediterránea: África y Oriente Próximo", "exterior"),
    "9.5": (9, "La cooperación internacional para el desarrollo", "exterior"),
    "9.6": (9, "Una política de defensa para la paz y seguridad de España", "defensa"),
}


def bloque_de_pagina(pno: int) -> int:
    for i in range(len(BLOQUES_META) - 1, -1, -1):
        if pno >= BLOQUES_META[i][2]:
            return BLOQUES_META[i][0]
    return 1


def limpiar_ocr(texto: str) -> str:
    for pat, rep in OCR_FIXES:
        texto = re.sub(pat, rep, texto)
    return re.sub(r"[ \t]+", " ", texto).strip()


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


def cargar_lineas_ordenadas(p_ini: int, p_fin: int) -> list[dict]:
    todas: list[dict] = []
    for pno in range(p_ini, p_fin + 1):
        jf = OCR_DIR / f"p{pno:03d}.json"
        raw = json.loads(jf.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            raw = [raw]
        body = [r for r in raw if not (r["y0"] > 2860 and len(r["t"].strip()) <= 4)]
        # Páginas portadilla de capítulo (18, 28, 36, 58, 79, 87, 92, 101, 107) llevan un gran titular de ancho completo
        long_lines = [r for r in body if (r["x1"] - r["x0"]) > 220]
        min_x = min((r["x0"] for r in long_lines), default=200)
        max_x = max((r["x1"] for r in long_lines), default=2000)
        gutter_x = (min_x + max_x) / 2
        banners = [r for r in body if pno in {m[2] for m in BLOQUES_META} and r["y0"] < 1400 and r["x0"] < 800 and r["x1"] > 1400]
        cands = [r for r in body if r not in banners]
        col0 = sorted([r for r in cands if r["x0"] < gutter_x - 30], key=lambda r: (r["y0"], r["x0"]))
        col1 = sorted([r for r in cands if r["x0"] >= gutter_x - 30], key=lambda r: (r["y0"], r["x0"]))
        banners.sort(key=lambda r: r["y0"])

        for col_id, grp in [("B", banners), ("C0", col0), ("C1", col1)]:
            if col_id != "B" and grp:
                # Fusionar etiquetas en margen izquierdo (1., 2., 3-, •, a)) con la línea de texto contigua al mismo y0 (±25 px)
                merged = []
                used = set()
                for idx, r in enumerate(grp):
                    if idx in used:
                        continue
                    t = r["t"].strip()
                    if len(t) <= 6 and (r["x1"] - r["x0"]) < 105 and re.match(r"^(?:\d{1,2}[.,-]?|[•—-]|[a-e]\))$", t):
                        # Buscar línea a su derecha en la misma columna con |dy| <= 25
                        cand = None
                        best_dy = 26
                        for j, r2 in enumerate(grp):
                            if j == idx or j in used:
                                continue
                            if r2["x0"] > r["x0"] + 20:
                                dy = abs(r2["y0"] - r["y0"])
                                if dy < best_dy:
                                    best_dy = dy
                                    cand = j
                        if cand is not None:
                            r2 = grp[cand]
                            lbl = re.sub(r"[-,]$", ".", t) if re.match(r"^\d{1,2}[-,]$", t) else t
                            merged.append({**r2, "t": f"{lbl} {r2['t'].strip()}", "x0": min(r["x0"], r2["x0"])})
                            used.add(idx)
                            used.add(cand)
                            continue
                    merged.append(r)
                grp = sorted(merged, key=lambda r: (r["y0"], r["x0"]))
            col_long = [r["x0"] for r in grp if (r["x1"] - r["x0"]) > 450 and not r["t"].strip().startswith(("—", "-", "•", "1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9."))]
            col_left = min(col_long) if col_long else (250 if col_id == "C0" else 1280)
            for r in grp:
                t = r["t"].strip()
                if pno in {m[2] for m in BLOQUES_META} and r["y0"] < 1400 and re.fullmatch(r"[IVX]+\.?", t):
                    continue
                for pat, rep in RAW_LINE_FIXES:
                    t = re.sub(pat, rep, t)
                todas.append({**r, "t": t, "pagina": pno, "col": col_id, "col_left": col_left})
    return todas


def agrupar_parrafos(lines: list[dict]) -> list[dict]:
    items: list[dict] = []
    cur: dict | None = None

    def flush():
        nonlocal cur
        if cur is not None:
            txt = unir_lineas_raw(cur["lineas"])
            if txt:
                items.append({**cur, "texto": txt})
            cur = None

    prev = None
    for r in lines:
        pno = r["pagina"]
        t = r["t"]
        same_col = prev is not None and prev["pagina"] == pno and prev["col"] == r["col"]
        dy = (r["y0"] - prev["y0"]) if same_col else 999
        width = r["x1"] - r["x0"]
        indent = (r["x0"] - r["col_left"]) >= 32
        is_bullet = bool(re.match(r"^(?:[•—-]+|[a-e]\))\s+", t))
        is_num_start = bool(re.match(r"^(?:\d{1,2}(?:\.\d{1,2}){0,2})[.,]?\s+[A-ZÁÉÍÓÚÑ]", t)) and not re.match(r"^\d{1,2}\s+(?:de\s+|años|meses|por\b)", t)
        prev_ended = prev is not None and prev["t"].rstrip().endswith((".", ":", "!", "?", ";"))
        is_gap = same_col and dy >= 82
        prev_short_and_ended = prev is not None and prev_ended and (prev["x1"] - prev["col_left"]) < 720

        in_bullet = cur is not None and cur["is_bullet"]
        if in_bullet:
            new_block = is_bullet or is_num_start or is_gap or (not same_col and prev_ended and prev_short_and_ended)
        else:
            new_block = (
                cur is None
                or is_bullet
                or is_num_start
                or is_gap
                or (same_col and indent and dy >= 48 and prev_ended)
                or (not same_col and prev_ended and (indent or prev_short_and_ended))
            )

        # Cabecera multilínea en mayúsculas o numerada corta
        if cur is not None and not is_bullet and not is_num_start and same_col and dy < 75 and (
            (re.sub(r"[^A-Za-zÁÉÍÓÚÑ]", "", cur["lineas"][0]).isupper() and re.sub(r"[^A-Za-zÁÉÍÓÚÑ]", "", t).isupper())
            or (re.match(r"^\d+\.\d+", cur["lineas"][0]) and len(" ".join(cur["lineas"])) < 70 and not cur["lineas"][-1].endswith((".", ":")))
        ):
            new_block = False

        if new_block:
            flush()
            cur = {"pagina": pno, "bloque": bloque_de_pagina(pno), "lineas": [t], "is_bullet": is_bullet, "is_num": is_num_start, "max_w": width}
        else:
            cur["lineas"].append(t)
            cur["max_w"] = max(cur["max_w"], width)
        prev = r
    flush()
    return items


def titulo_desde_texto(texto: str, max_len: int = 115) -> str:
    primera = texto.split("\n")[0].strip()
    for m in re.finditer(r"(?:\.(?:\s|$)|:(?:\s|$))", primera):
        pos = m.start()
        if 12 <= pos <= 130:
            pref = primera[:pos]
            if not re.search(r"\b(?:etc|art|arts|núm|ee\.uu|c\.e\.e)$", pref, re.I):
                return pref.strip().rstrip(".,;:")
    if len(primera) <= max_len:
        return primera.rstrip(".,;:")
    return primera[:max_len].rsplit(" ", 1)[0].rstrip(".,;:") + "…"


def construir(pdf_path: str) -> dict:
    doc = fitz.open(pdf_path)
    assert len(doc) == PAGINAS, f"Esperadas {PAGINAS} páginas, hay {len(doc)}"

    intro_items = agrupar_parrafos(cargar_lineas_ordenadas(8, 17))
    presentacion_texto = "\n\n".join(limpiar_ocr(it["texto"]) for it in intro_items if it["texto"] != "INTRODUCCION")

    body_lines = [r for r in cargar_lineas_ordenadas(18, 115) if r["col"] != "B"]
    items = agrupar_parrafos(body_lines)

    bloques = [{"id": bid, "titulo": tit, "lema": "", "cita": "", "intro": "", "pagina": pag} for bid, tit, pag in BLOQUES_META]
    secciones: list[dict] = []
    sec_by_id: dict[str, dict] = {}
    medidas: list[dict] = []
    n_counter = 0

    def get_sec(sid: str, pno: int) -> dict:
        if sid not in sec_by_id:
            b_id, tit, _ = SECCIONES_OFICIALES[sid]
            s = {"id": sid, "bloque": b_id, "titulo": tit, "tituloFrase": tit, "intro": "", "pagina": pno, "subapartados": []}
            sec_by_id[sid] = s
            secciones.append(s)
        return sec_by_id[sid]

    PROPUESTA_RE = re.compile(
        r"\b(?:se\s+(?:creará|crearán|fomentará|potenciará|establecerá|establecerán|modificará|ampliará|impulsará|desarrollará|desarrollarán|adoptará|adoptarán|aplicará|aplicarán|facilitará|reforzará|regulará|modernizará|revisará|mejorará|dotará|mantendrá|promoverá|garantizará|asegurará|implantará|destinará|incrementará|reducirá|priorizará|realizará|elaborará|reformará|propondrá|presentará|promulgará|aprobará|iniciará|extenderá|profundizará|culminará|completará|consolidará|acometerá)|(?:impulsaremos|fomentaremos|desarrollaremos|potenciaremos|estableceremos|crearemos|garantizaremos|aseguraremos|aplicaremos|apoyaremos|promoveremos|reformaremos|proponemos|mantendremos|abordaremos|seguiremos|ampliaremos|profundizaremos|continuaremos|facilitaremos))\b",
        re.I,
    )
    SOLO_INTRO_RE = re.compile(r"(?:las siguientes|siguientes medidas|siguientes líneas|aspectos|siguientes actuaciones|destinadas a|tales efectos|siguientes acciones|los siguientes objetivos):$", re.I)

    CIFRAS_PAT = [
        (r"más de 4 años", "4 años", "horizonte", "horizonte de modernización superior a cuatro años"),
        (r"65 años", "65 años", "edad jubilación", "edad ordinaria y desarrollo de la jubilación gradual"),
        (r"60 y los 64 años", "60-64 años", "jubilación gradual", "jubilación anticipada parcial entre los 60 y los 64 años"),
        (r"menores de 20 años", "20 años", "edad límite", "programa de formación e inserción para jóvenes menores de 20 años"),
        (r"cuatro a cinco años", "4-5 años", "edad escolarización", "escolarización infantil de cuatro a cinco años"),
        (r"tres años", "3 años", "periodo control", "control de seguridad nuclear en los últimos tres años"),
        (r"80 por 100|80%", "80 %", "cobertura", "porcentaje de cobertura o financiación mencionado"),
        (r"16 años", "16 años", "escolaridad obligatoria", "extensión de la enseñanza obligatoria y gratuita hasta los 16 años"),
        (r"0,7\s*%", "0,7 %", "PIB ayuda al desarrollo", "objetivo de ayuda oficial al desarrollo"),
    ]

    cifras_globales = []
    plazos_globales = []

    cur_bloque = 1
    cur_sec: dict | None = None
    cur_sub_idx: int | None = None
    seen_measure_in_leaf = False

    def add_medida(txt_limpio: str, pag: int):
        nonlocal n_counter
        n_counter += 1
        tit = titulo_desde_texto(txt_limpio)
        sid = cur_sec["id"]
        b_id = cur_sec["bloque"]
        cat = SECCIONES_OFICIALES[sid][2]
        tl = txt_limpio.lower()
        if sid in ("4.1",) and any(k in tl for k in ("científica", "investigación", "i+d", "csic", "tecnológic")):
            cat = "innovacion"
        elif sid == "3.6" and "comunicac" in tl:
            cat = "innovacion"
        elif sid == "3.8" and any(k in tl for k in ("monetari", "crédito", "banco", "bolsa", "ahorro")):
            cat = "fiscalidad"
        elif sid == "5.1" and any(k in tl for k in ("empleo", "salario", "contratación", "laboral")):
            cat = "empleo"
        elif sid == "5.2" and any(k in tl for k in ("empleo", "primer empleo", "contratación")):
            cat = "empleo"
        elif sid == "5.2" and "servicio militar" in tl:
            cat = "defensa"

        cifras = []
        for pat, val, unit, desc in CIFRAS_PAT:
            mc = re.search(pat, txt_limpio, re.I)
            if mc:
                ctx = mc.group(0)
                if ctx not in cifras:
                    cifras.append(ctx)
                    cifras_globales.append({"valor": val, "unidad": unit, "texto": desc, "contexto": ctx, "medida": n_counter})
        plazo = None
        for p_pat, p_lbl in [(r"próxima legislatura|en los próximos cuatro años|cuatro años", "Legislatura (4 años)"), (r"de inmediato|inmediatamente|urgente", "Inmediata"), (r"progresivamente|a medio plazo", "Progresivo / medio plazo")]:
            if re.search(p_pat, tl):
                plazo = p_lbl
                plazos_globales.append({"plazo": p_lbl, "texto": tit, "medida": n_counter})
                break

        deroga = None
        if "derog" in tl:
            m_der = re.search(r"deroga\w+\s+(?:de(?:l| la)?\s+)?([^,.;]{5,65})", txt_limpio, re.I)
            if m_der:
                deroga = m_der.group(1).strip()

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

    SEC_CODE_RE = re.compile(r"^(\d+\.\d{1,2})[.,]?\s+(.+)$")
    SUB_CODE_RE = re.compile(r"^(\d+\.\d+\.\d+(?:\.\d+)?)[.,]?\s+(.+)$")

    for it in items:
        raw_txt = it["texto"].strip()
        pno = it["pagina"]
        b_id = it["bloque"]
        if b_id != cur_bloque:
            cur_bloque = b_id
            cur_sec = None
            cur_sub_idx = None
            seen_measure_in_leaf = False

        # 1. ¿Es sección oficial (N.M)?
        m_sub = SUB_CODE_RE.match(raw_txt)
        m_sec = SEC_CODE_RE.match(raw_txt)

        if m_sec and m_sec.group(1) in SECCIONES_OFICIALES and len(m_sec.group(2)) <= 95:
            sid = m_sec.group(1)
            # Solo aceptar si pertenece al bloque de la página o bloque siguiente inmediato
            if SECCIONES_OFICIALES[sid][0] == b_id:
                cur_sec = get_sec(sid, pno)
                cur_sub_idx = None
                seen_measure_in_leaf = False
                continue

        # 2. ¿Es subsección N.M.K?
        if m_sub and cur_sec is not None and len(m_sub.group(2)) <= 110 and not it["is_bullet"]:
            rest = limpiar_ocr(m_sub.group(2).rstrip(".:"))
            cur_sec["subapartados"].append({"titulo": rest, "intro": ""})
            cur_sub_idx = len(cur_sec["subapartados"]) - 1
            seen_measure_in_leaf = False
            continue

        # 3. Subtítulo corto sin numeración
        if cur_sec is not None and not it["is_bullet"] and not it["is_num"] and len(raw_txt) <= 68 and it["max_w"] < 760 and not raw_txt.endswith((",", ";", ".", ":")) and not re.match(r"^(?:Se\s+|El PSOE|En definitiva|Para )", raw_txt):
            cur_sec["subapartados"].append({"titulo": limpiar_ocr(raw_txt), "intro": ""})
            cur_sub_idx = len(cur_sec["subapartados"]) - 1
            seen_measure_in_leaf = False
            continue

        if cur_sec is None:
            # Intro del bloque antes de la primera sección real (ej. p.18, 28, 36, 58, 79, 87, 92, 101, 107)
            b = bloques[b_id - 1]
            b["intro"] = (b["intro"] + "\n\n" + limpiar_ocr(raw_txt)).strip()
            continue

        txt_limpio = limpiar_ocr(raw_txt)
        if not txt_limpio or len(txt_limpio) < 16:
            continue

        if (it["is_bullet"] or it["is_num"]) and not SOLO_INTRO_RE.search(txt_limpio):
            add_medida(txt_limpio, pno)
            seen_measure_in_leaf = True
        elif SOLO_INTRO_RE.search(txt_limpio) and len(txt_limpio) < 250:
            if cur_sub_idx is not None:
                prev_i = cur_sec["subapartados"][cur_sub_idx]["intro"]
                cur_sec["subapartados"][cur_sub_idx]["intro"] = (prev_i + "\n\n" + txt_limpio).strip()
            elif not seen_measure_in_leaf:
                cur_sec["intro"] = (cur_sec["intro"] + "\n\n" + txt_limpio).strip()
        elif PROPUESTA_RE.search(txt_limpio):
            add_medida(txt_limpio, pno)
            seen_measure_in_leaf = True
        else:
            if cur_sub_idx is not None and not seen_measure_in_leaf:
                prev_i = cur_sec["subapartados"][cur_sub_idx]["intro"]
                cur_sec["subapartados"][cur_sub_idx]["intro"] = (prev_i + "\n\n" + txt_limpio).strip()
            elif not seen_measure_in_leaf:
                cur_sec["intro"] = (cur_sec["intro"] + "\n\n" + txt_limpio).strip()
            elif len(txt_limpio) >= 85:
                add_medida(txt_limpio, pno)

    return {
        "id": "psoe",
        "partido": "Partido Socialista Obrero Español",
        "siglas": "PSOE",
        "color": "#e30613",
        "colorClaro": "#f4a3a8",
        "resultados": ["psoe"],
        "vacio": False,
        "programa": "Por buen camino",
        "subtitulo": "Programa electoral 1986/1990 para las elecciones generales del 22 de junio de 1986",
        "elecciones": "Elecciones generales · 22 de junio de 1986",
        "pdf": "/programas/psoe-programa-22j-1986.pdf",
        "fuentePdf": FUENTE_PDF,
        "paginas": PAGINAS,
        "fechaPdf": "2006-04-05",
        "unidadMedida": "medida",
        "unidadMedidas": "medidas",
        "observaciones": [
            "El PDF oficial es un escaneo a dos columnas sin capa de texto (digitalizado el 2006-04-05); la copia web se reencoded en blanco y negro para quedar por debajo de 3 MB conservando las 118 páginas.",
            f"El texto procede de Windows OCR tras pretratamiento de contraste sobre imágenes escaladas a 2200 px; el programa se organiza en nueve capítulos temáticos más una Introducción y un Epílogo final (pp. 116-118), con {len(medidas)} medidas y compromisos programáticos numerados del 1 al {len(medidas)}.",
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
        print("Uso: python scripts/extract_psoe_1986.py <pdf> <salida.json> [--depurar <volcado.txt>]")
        sys.exit(1)
    pdf_path, out_path = sys.argv[1], sys.argv[2]
    depurar = sys.argv[sys.argv.index("--depurar") + 1] if "--depurar" in sys.argv else None
    data = construir(pdf_path)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {out_path}: {len(data['bloques'])} bloques, {len(data['secciones'])} secciones, {len(data['medidas'])} medidas, {len(data['cifras'])} cifras, {len(data['plazos'])} plazos")
    if depurar:
        lines = ["=== PRESENTACION ===", data["presentacion"]["texto"][:1500], "\n=== SECCIONES ==="]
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
