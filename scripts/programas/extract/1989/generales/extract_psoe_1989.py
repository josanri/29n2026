"""Extrae el programa del PSOE («España en progreso») para las elecciones generales del 29 de octubre de 1989.

El PDF oficial (68 páginas) es un escaneo sin capa de texto a tres columnas por página (salvo
la introducción y las portadillas de capítulo), leído con Windows OCR (`es-ES`) a 300 dpi en
`.cache/1989/psoe-ocr/d300/`:
- Páginas 1-4: cubierta y páginas en blanco.
- Página 5: Sumario.
- Páginas 6-7: Introducción.
- Páginas 8-67: 20 capítulos temáticos con lema propio.
- Página 68: contraportada.

Uso: python scripts/extract_psoe_1989.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
OCR_DIR = ROOT / ".cache" / "1989" / "psoe-ocr" / "d300"
PAGINAS = 68
FUENTE_PDF = "https://www.psoe.es/transparencia/informacion-politica-organizativa/programa/"

GUIONES_COMPUESTOS = (
    "socio-", "técnico-", "económico-", "político-", "agro-", "intra-", "inter-", "micro-", "macro-", "infra-", "anti-", "auto-", "semi-", "multi-", "re-", "co-", "sub-", "pre-", "extra-", "ultra-", "post-",
)

OCR_FIXES = [
    (r"\bEI\b", "El"),
    (r"\beI\b", "el"),
    (r"\bOS socialistas\b", "Los socialistas"),
    (r"\b10 (?=(?:hecho|que|cual|más|referente|contrario|ya|hace|demás|anterior)\b)", "lo "),
    (r"\btas (?=(?:ventajas|medidas|reformas|pensiones|infraestructuras|administraciones)\b)", "las "),
    (r"\beI\b", "el"),
    (r"\be\s+(?=[A-ZÁÉÍÓÚÑ])", ""),
    (r"\bPimera Potencia\b", "Primera Potencia"),
    (r"\bPcpmitan\b", "permitan"),
    (r"\bProgramo\b", "Programa"),
    (r"\batrasoz\b", "atraso."),
    (r"\bt\?ibutarias\b", "tributarias"),
    (r"\bfibras\b", "fibras"),
    (r"\bcono espacio\b", "corto espacio"),
    (r"\bretuerza\b", "refuerza"),
    (r"\bintemacional\w*", lambda m: m.group(0).replace("tem", "tern")),
    (r"\bpromo-?\s*oionar\b", "promocionar"),
    (r"\bdemocratiza-?\s*doras\b", "democratizadoras"),
    (r"\bmontón\b", "montón"),
    (r"\bdesarr[o0]l{1,2}o\b", "desarrollo"),
    (r"\bgubernamentali\b", "gubernamental;"),
    (r"\bempleoj\b", "empleo,"),
    (r"\bcade\s+desarrollo\b", "ca de desarrollo"),
    (r"[•●■▪]+\s*", ""),
    (r"^[-—]+\s*", ""),
    (r"\s+([,.;:])", r"\1"),
    (r" {2,}", " "),
]

BLOQUES_META = [
    (1, "1992", "Una oportunidad para impulsar España", 8, "exterior"),
    (2, "Política económica e industrial", "Crecimiento y redistribución", 12, "fiscalidad"),
    (3, "Empleo", "Más y mejor empleo", 17, "empleo"),
    (4, "Derechos de los trabajadores", "Participar para mejorar las condiciones de trabajo", 20, "empleo"),
    (5, "Protección social", "Proteger a los mayores y reducir la desigualdad", 23, "social"),
    (6, "Educación", "Calidad y formación profesional", 27, "educacion"),
    (7, "Sanidad", "Mejor atención al enfermo", 30, "sanidad"),
    (8, "Vivienda", "Una nueva orientación", 32, "vivienda"),
    (9, "Infraestructuras", "Acortar distancias", 33, "infraestructuras"),
    (10, "Agricultura, pesca y medio rural", "Elevar rentas y rejuvenecer la población", 37, "rural"),
    (11, "Medio ambiente", "Cuidar la naturaleza y la ciudad", 40, "energia"),
    (12, "Drogas", "Luchar contra el tráfico", 44, "seguridad"),
    (13, "Seguridad ciudadana", "Defender la convivencia", 46, "seguridad"),
    (14, "Justicia", "Más eficacia y rapidez", 49, "justicia"),
    (15, "Cultura", "Un nuevo ímpetu cultural", 51, "identidad"),
    (16, "Jóvenes", "La generación del 92", 54, "familia"),
    (17, "Mujeres", "Avanzar en la igualdad real", 56, "social"),
    (18, "Consumidores", "Información y participación", 58, "social"),
    (19, "Administraciones Públicas", "Un servicio al ciudadano", 60, "administracion"),
    (20, "Política exterior, paz y seguridad", "Paz, desarrollo y derechos humanos", 64, "exterior"),
]

OPENER_MAP = {m[3]: m for m in BLOQUES_META}


def bloque_de_pagina(pno: int) -> int:
    for b_id, _, _, pag, _ in reversed(BLOQUES_META):
        if pno >= pag:
            return b_id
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


def cargar_lineas() -> tuple[list[dict], list[dict]]:
    """Devuelve (intro_lines, body_lines) ordenadas por columna."""
    intro: list[dict] = []
    body_out: list[dict] = []

    for pno in range(6, 68):
        raw = json.loads((OCR_DIR / f"p{pno:03d}.json").read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            raw = [raw]
        clean = [r for r in raw if not (r["y0"] > 3220 and len(r["t"].strip()) <= 3)]

        if pno <= 7:
            ordered = sorted(clean, key=lambda r: (r["y0"], r["x0"]))
            col_left = min((r["x0"] for r in ordered if (r["x1"] - r["x0"]) > 500), default=600)
            for r in ordered:
                t = r["t"].strip()
                if pno == 6 and t == "INTRODUCCION":
                    continue
                intro.append({**r, "t": t, "pagina": pno, "col": "S", "col_left": col_left})
            continue

        is_opener = pno in OPENER_MAP
        if is_opener:
            # En portadillas de capítulo: y0 < 1500 son titulares grandes de portada (omitir),
            # x0 < c2_cut son el bloque cursiva de intro, x0 >= c2_cut es la columna 3 (texto cuerpo)
            body_area = [r for r in clean if r["y0"] >= 1520]
            # Columna 3 suele empezar alrededor x0 >= 1650
            c2_start = 1600
            c2_lines = sorted([r for r in body_area if r["x0"] >= c2_start], key=lambda r: (r["y0"], r["x0"]))
            intro_box = sorted([r for r in body_area if r["x0"] < c2_start], key=lambda r: (r["y0"], r["x0"]))
            # Nota: en varias portadillas el bloque cursiva tiene tinta gris clara con cortes OCR; lo guardamos solo si es legible
            for r in intro_box:
                t = r["t"].strip()
                if len(t) > 3:
                    body_out.append({**r, "t": t, "pagina": pno, "col": "OP_INTRO", "col_left": 180})
            c2_left = min((r["x0"] for r in c2_lines if (r["x1"] - r["x0"]) > 350 and not r["t"].strip().startswith(("•", "—"))), default=1700)
            for r in c2_lines:
                body_out.append({**r, "t": r["t"].strip(), "pagina": pno, "col": "C2", "col_left": c2_left})
            continue

        cands = clean
        long_cands = [r for r in cands if (r["x1"] - r["x0"]) > 250]
        min_x = min((r["x0"] for r in long_cands), default=220)
        max_x = max((r["x1"] for r in long_cands), default=2400)
        span = max_x - min_x
        c1_cut = min_x + span * 0.34
        c2_cut = min_x + span * 0.67

        c0 = sorted([r for r in cands if r["x0"] < c1_cut - 30], key=lambda r: (r["y0"], r["x0"]))
        c1 = sorted([r for r in cands if c1_cut - 30 <= r["x0"] < c2_cut - 30], key=lambda r: (r["y0"], r["x0"]))
        c2 = sorted([r for r in cands if r["x0"] >= c2_cut - 30], key=lambda r: (r["y0"], r["x0"]))

        for cid, grp in [("C0", c0), ("C1", c1), ("C2", c2)]:
            col_long = [r["x0"] for r in grp if (r["x1"] - r["x0"]) > 300 and not r["t"].strip().startswith(("•", "—", "-", "e "))]
            col_left = min(col_long) if col_long else (230 if cid == "C0" else 960 if cid == "C1" else 1700)
            for r in grp:
                t = r["t"].strip()
                # Ignorar pequeños recuadros/citas al pie con texto suelto fragmentado (< 10 chars en y > 2600 en col0/col1)
                body_out.append({**r, "t": t, "pagina": pno, "col": cid, "col_left": col_left})

    return intro, body_out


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
    intro_lines, body_lines = cargar_lineas()

    # Presentación
    intro_paras: list[list[str]] = []
    cur_p: list[str] = []
    prev = None
    for r in intro_lines:
        dy = (r["y0"] - prev["y0"]) if (prev and prev["pagina"] == r["pagina"]) else 999
        indent = r["x0"] >= r["col_left"] + 45
        if cur_p and ((indent and dy >= 42) or dy >= 62):
            intro_paras.append(cur_p)
            cur_p = [r["t"]]
        else:
            cur_p.append(r["t"])
        prev = r
    if cur_p:
        intro_paras.append(cur_p)
    presentacion_texto = "\n\n".join(limpiar_ocr(unir_lineas_raw(p)) for p in intro_paras)

    # Descartar las cajas cursivas de apertura (OP_INTRO) si están cortadas por tinta clara, o conservarlas limpias como intro de bloque
    bloques = [{"id": bid, "titulo": tit, "lema": lema, "cita": "", "intro": "", "pagina": pag} for bid, tit, lema, pag, _ in BLOQUES_META]

    # Agrupar body_lines (columnas normales) en párrafos y cabeceras en negrita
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
    for r in body_lines:
        if r["col"] == "OP_INTRO":
            continue
        pno = r["pagina"]
        b_id = bloque_de_pagina(pno)
        t = r["t"]
        same_col = prev is not None and prev["pagina"] == pno and prev["col"] == r["col"]
        dy = (r["y0"] - prev["y0"]) if same_col else 999
        width = r["x1"] - r["x0"]
        indent = (r["x0"] - r["col_left"]) >= 30
        is_bullet = bool(re.match(r"^(?:[•—-]+|e\s+(?=[A-ZÁÉÍÓÚÑ]))", t))
        prev_ended = prev is not None and prev["t"].rstrip().endswith((".", ":", "!", "?", ";"))
        is_gap = same_col and dy >= 75
        prev_short_and_ended = prev is not None and prev_ended and (prev["x1"] - prev["col_left"]) < 520

        # Detectar subtítulo en negrita (1-2 líneas cortas tras hueco vertical >= 72 o inicio de col en portadilla C2, sin punto final)
        is_heading_line = (
            not is_bullet
            and not indent
            and (same_col and dy >= 72 or (pno in OPENER_MAP and prev is None or (prev and prev["pagina"] != pno)))
            and len(t) <= 38
            and width < 580
            and not t.endswith((".", ",", ";", ":"))
            and re.match(r"^[A-ZÁÉÍÓÚÑ1-9]", t)
        )

        # Caso especial: continuación de un subtítulo de 2 líneas (dy < 72, cur es heading sin punto)
        if cur is not None and cur["is_head"] and same_col and dy < 72 and len(t) <= 38 and width < 560 and not t.endswith((".", ",", ";", ":")) and not indent:
            cur["lineas"].append(t)
            prev = r
            continue

        if is_heading_line:
            flush()
            cur = {"pagina": pno, "bloque": b_id, "lineas": [t], "is_bullet": False, "is_head": True, "max_w": width}
            prev = r
            continue

        if cur is not None and cur["is_head"]:
            flush()

        in_bullet = cur is not None and cur["is_bullet"]
        if in_bullet:
            new_block = is_bullet or is_gap or (not same_col and prev_ended and prev_short_and_ended)
        else:
            new_block = (
                cur is None
                or is_bullet
                or is_gap
                or (same_col and indent and dy >= 42 and prev_ended)
                or (not same_col and prev_ended and (indent or prev_short_and_ended))
            )

        if new_block:
            flush()
            cur = {"pagina": pno, "bloque": b_id, "lineas": [t], "is_bullet": is_bullet, "is_head": False, "max_w": width}
        else:
            cur["lineas"].append(t)
            cur["max_w"] = max(cur["max_w"], width)
        prev = r
    flush()

    secciones: list[dict] = []
    medidas: list[dict] = []
    sec_counts = {bid: 0 for bid, _, _, _, _ in BLOQUES_META}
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
        r"\b(?:se\s+(?:creará|crearán|fomentará|potenciará|establecerá|establecerán|modificará|ampliará|impulsará|desarrollará|desarrollarán|adoptará|aplicará|facilitará|reforzará|regulará|modernizará|revisará|mejorará|dotará|mantendrá|promoverá|garantizará|asegurará|implantará|destinará|incrementará|reducirá|priorizará|realizará|elaborará|reformará|propondrá|presentará|promulgará|aprobará|iniciará|extenderá|profundizará|culminará|completará|consolidará|acometerá|proseguirá|apoyará|defenderá)|(?:impulsaremos|fomentaremos|desarrollaremos|potenciaremos|estableceremos|crearemos|garantizaremos|aseguraremos|aplicaremos|apoyaremos|promoveremos|reformaremos|proponemos|nos proponemos|mantendremos|abordaremos|seguiremos|ampliaremos|profundizaremos|continuaremos|facilitaremos|proseguiremos|favoreceremos|intensificaremos|defenderemos|atenderemos|mejoraremos|desconcentraremos|agilizaremos|perfeccionaremos))\b",
        re.I,
    )
    SOLO_INTRO_RE = re.compile(r"(?:las siguientes|siguientes medidas|siguientes líneas|destinadas a|tales efectos|siguientes actuaciones|nos proponemos|proponemos|siguientes objetivos|en concreto|centrando los esfuerzos en|se basará en|concreto, acrecentar):$|:\s*$", re.I)

    def cat_de(b_id: int, txt: str) -> str:
        tl = txt.lower()
        base = BLOQUES_META[b_id - 1][4]
        if b_id == 1:
            if any(k in tl for k in ("empleo", "diálogo social", "salarios")): return "empleo"
            if any(k in tl for k in ("fiscal", "impuesto", "tribut")): return "fiscalidad"
            if any(k in tl for k in ("tecnolog", "i+d", "científ")): return "innovacion"
        elif b_id == 2:
            if any(k in tl for k in ("fiscal", "impuesto", "irpf", "iva", "hacienda", "fraude")): return "fiscalidad"
            if any(k in tl for k in ("energía", "eléctric", "petróleo", "carbón", "gas")): return "energia"
            if any(k in tl for k in ("tecnolog", "industria", "i+d", "pyme", "empresa", "investigación", "innovac")): return "innovacion"
            if any(k in tl for k in ("turismo",)): return "rural"
            if any(k in tl for k in ("empleo", "paro")): return "empleo"
        elif b_id == 5:
            if any(k in tl for k in ("pension", "jubilac")): return "social"
            if any(k in tl for k in ("desempleo", "paro")): return "empleo"
        elif b_id == 6:
            if any(k in tl for k in ("investigación", "universidad", "ciencia")): return "educacion"
        elif b_id == 9:
            if any(k in tl for k in ("telecomunicac", "correo", "correos", "radiodifusión")): return "innovacion"
            if any(k in tl for k in ("agua", "hidráulic", "cuencas")): return "rural"
        elif b_id == 10:
            if any(k in tl for k in ("comarcas", "territorial", "montaña")): return "rural"
        elif b_id == 19:
            if any(k in tl for k in ("autonom", "comunidades autónomas", "corporaciones locales", "ayuntamiento", "diputac")): return "territorio"
            if any(k in tl for k in ("presupuest", "gasto público")): return "fiscalidad"
        elif b_id == 20:
            if any(k in tl for k in ("defensa", "fuerzas armadas", "otan", "desarme", "militar")): return "defensa"
        return base

    CIFRAS_PAT = [
        (r"6\.000\s*km|6,000\s*krn", "6.000 km", "autopistas y autovías", "red de autopistas y autovías al término del I Plan de Carreteras"),
        (r"15\.000\s*km\.?", "15.000 km", "carreteras", "kilómetros de carreteras acondicionados y repuestos"),
        (r"cuarenta y cinco años", "45 años", "edad protección paro", "protección hasta jubilación para desempleados mayores de 45 años"),
        (r"cincuenta y dos años", "52 años", "subsidio eventuales", "reducción a 52 años de la edad de acceso al subsidio para eventuales agrarios"),
        (r"cero a tres años|tres a seis años", "0-6 años", "educación infantil", "ampliación de oferta 0-3 años y escolarización plena de 3-6 años"),
        (r"media de los países de la OCDE", "OCDE", "ayuda al desarrollo", "aproximación de la Ayuda Oficial al Desarrollo a la media de la OCDE"),
        (r"16 años", "16 años", "edad escolarización", "escolarización obligatoria hasta los 16 años"),
        (r"65 años", "65 años", "edad jubilación", "referencia al sistema de pensiones a los 65 años"),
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

        if it["is_head"]:
            tit_sec = limpiar_ocr(raw_txt.rstrip(".:"))
            cur_sec = new_sec(b_id, tit_sec, pno)
            seen_measure = False
            continue

        if cur_sec is None:
            cur_sec = new_sec(b_id, BLOQUES_META[b_id - 1][1], pno)
            seen_measure = False

        txt_limpio = limpiar_ocr(raw_txt)
        if not txt_limpio or len(txt_limpio) < 18:
            continue

        if it["is_bullet"] and not SOLO_INTRO_RE.search(txt_limpio):
            is_meas = True
        elif SOLO_INTRO_RE.search(txt_limpio) and len(txt_limpio) < 220:
            is_meas = False
        elif PROPUESTA_RE.search(txt_limpio) or (seen_measure and len(txt_limpio) >= 95):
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
                if mc and val != "1992":
                    ctx = mc.group(0)
                    if ctx not in cifras:
                        cifras.append(ctx)
                        cifras_globales.append({"valor": val, "unidad": unit, "texto": desc, "contexto": ctx, "medida": n_counter})
            plazo = None
            tl = txt_limpio.lower()
            for p_pat, p_lbl in [(r"próxima legislatura|próximos cuatro años", "Legislatura (4 años)"), (r"horizonte 92|para 1992|en 1992", "Horizonte 1992"), (r"de inmediato|inmediato|urgente", "Inmediata"), (r"progresivamente|a medio plazo", "Progresivo / medio plazo")]:
                if re.search(p_pat, tl):
                    plazo = p_lbl
                    plazos_globales.append({"plazo": p_lbl, "texto": tit, "medida": n_counter})
                    break
            deroga = None
            if "derog" in tl:
                md = re.search(r"deroga\w+\s+(?:de(?:l| la)?\s+)?([^,.;]{5,65})", txt_limpio, re.I)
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

    # Retirar secciones vacías (si un subtitulo quedó sin medidas por ruido OCR de portadilla)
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
        "programa": "España en progreso",
        "subtitulo": "Programa electoral para las elecciones generales del 29 de octubre de 1989",
        "elecciones": "Elecciones generales · 29 de octubre de 1989",
        "pdf": "/programas/psoe-programa-29o-1989.pdf",
        "fuentePdf": FUENTE_PDF,
        "paginas": PAGINAS,
        "fechaPdf": "2006-04-05",
        "unidadMedida": "medida",
        "unidadMedidas": "medidas",
        "observaciones": [
            "El PDF oficial es un documento escaneado sin capa de texto a tres columnas (digitalizado el 2006-04-05). El texto procede de Windows OCR sobre imágenes a 300 dpi.",
            "El escaneo oficial salta algunas páginas respecto a la paginación impresa del folleto (en especial parte de Vivienda y de Jóvenes entre las páginas impresas 36-38 y 62-64), por lo que esos bloques recogen solo las páginas presentes en el PDF.",
            f"El programa organiza 20 capítulos temáticos con lema propio y apartados en negrita sin numeración correlativa de medidas: aquí se extraen {len(medidas)} medidas y compromisos programáticos numerados del 1 al {len(medidas)}.",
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
        print("Uso: python scripts/extract_psoe_1989.py <pdf> <salida.json> [--depurar <volcado.txt>]")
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
