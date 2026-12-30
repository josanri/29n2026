"""Extrae el programa del PSOE («España en positivo» / Elecciones Legislativas 1996) del 3 de marzo de 1996.

El PDF oficial (232 páginas, generado desde Word) tiene texto nativo seleccionable:
- Página 1: cubierta.
- Páginas 2-6: índice general (se omiten en medidas).
- Páginas 7-25: Manifiesto Electoral («Ante el siglo XXI», «La España de hoy», «El cambio conseguido»,
  «Los cambios que queremos», «Nuevas reformas para avanzar»), recogido en `presentacion`.
- Páginas 26-232: 12 capítulos romanos (I..XII) con secciones y viñetas («•», subviñetas «∗»).

Uso: python scripts/extract_psoe_1996.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias  # noqa: E402

FUENTE_PDF = "https://www.psoe.es/transparencia/informacion-politica-organizativa/programa/"

GUIONES_COMPUESTOS = (
    "socio-", "técnico-", "económico-", "político-", "científico-", "histórico-",
    "agro-", "intra-", "inter-", "micro-", "macro-", "infra-", "anti-", "auto-",
    "semi-", "multi-", "re-", "co-", "sub-", "pre-", "extra-", "ultra-", "post-",
    "medio-", "ibero-", "hispano-",
)

BLOQUES_META = [
    (1, "Objetivos principales: más empleo y más bienestar", "", 26, "empleo"),
    (2, "Jóvenes y mujeres en igualdad de oportunidades", "", 64, "social"),
    (3, "España somos todos", "", 75, "social"),
    (4, "Calidad de vida para todos", "", 98, "vivienda"),
    (5, "Necesitamos la naturaleza", "", 118, "energia"),
    (6, "Economía para el progreso", "", 128, "fiscalidad"),
    (7, "Crear riqueza desde la empresa", "", 155, "innovacion"),
    (8, "Un país bien comunicado", "", 171, "infraestructuras"),
    (9, "Democracia para el pueblo y desde el pueblo", "", 188, "democracia"),
    (10, "Un Estado eficaz, un país seguro", "", 199, "seguridad"),
    (11, "Una España fuerte en una Europa fuerte", "", 214, "exterior"),
    (12, "Paz y seguridad para un mundo nuevo", "", 218, "exterior"),
]


def limpiar_espacios(texto: str) -> str:
    texto = texto.replace("\u00ad", "").replace("\u2010", "-")
    texto = re.sub(r"\s+([,.;:!?])", r"\1", texto)
    texto = re.sub(r"[ \t]+", " ", texto).strip()
    return texto


def unir_lineas(ls: list[str]) -> str:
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


def agrupar_lineas_pagina(page: fitz.Page) -> list[dict]:
    """Reconstruye filas visuales ordenadas por y0/x0 evitando particiones de texto justificado."""
    raw_spans = []
    d = page.get_text("dict")
    for b in d.get("blocks", []):
        for l in b.get("lines", []):
            for s in l.get("spans", []):
                t = s["text"]
                if not t.strip():
                    continue
                # Descartar pie de página CourierNewPSMT (número de página centrado)
                if "CourierNew" in s["font"] and s["bbox"][1] > 760 and re.fullmatch(r"\s*\d{1,3}\s*", t):
                    continue
                raw_spans.append({
                    "t": t,
                    "x0": s["bbox"][0],
                    "y0": s["bbox"][1],
                    "x1": s["bbox"][2],
                    "font": s["font"],
                    "size": round(s["size"], 1),
                    "flags": s["flags"],
                })
    raw_spans.sort(key=lambda sp: (sp["y0"], sp["x0"]))
    rows: list[dict] = []
    for sp in raw_spans:
        placed = False
        for cur in reversed(rows):
            if abs(sp["y0"] - cur["anchor_y"]) <= 5.2:
                cur["spans"].append(sp)
                if sp["size"] >= 9.0:
                    cur["anchor_y"] = (cur["anchor_y"] + sp["y0"]) / 2 if cur["has_normal"] else sp["y0"]
                    cur["has_normal"] = True
                placed = True
                break
        if not placed:
            rows.append({
                "anchor_y": sp["y0"],
                "has_normal": sp["size"] >= 9.0,
                "spans": [sp],
            })
    for cur in rows:
        cur["spans"].sort(key=lambda s: s["x0"])
        txt = ""
        x1 = cur["spans"][0]["x0"]
        for s in cur["spans"]:
            gap = s["x0"] - x1
            sep = " " if txt and gap > 1.8 and not txt.endswith(" ") and not s["t"].startswith(" ") else ""
            txt += sep + s["t"]
            x1 = max(x1, s["x1"])
        cur["text"] = txt.strip()
        cur["x0"] = cur["spans"][0]["x0"]
        cur["y0"] = cur["anchor_y"]
        cur["x1"] = max(s["x1"] for s in cur["spans"])
        non_b = [sp for sp in cur["spans"] if "Symbol" not in sp["font"] and "Wingdings" not in sp["font"]]
        s0 = non_b[0] if non_b else cur["spans"][0]
        cur["font"] = s0["font"]
        cur["size"] = s0["size"]
        first = cur["spans"][0]
        cur["first_font"] = first["font"]
        cur["first_text"] = first["t"].strip()
    return [r for r in rows if r["text"]]


def roman_a_int(rom: str) -> int | None:
    mapa = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10, "XI": 11, "XII": 12}
    return mapa.get(rom.upper())


def construir(pdf_path: str) -> dict:
    doc = fitz.open(pdf_path)
    total_pags = len(doc)
    meta = doc.metadata or {}
    cdate = meta.get("creationDate", "")
    m_date = re.search(r"D:(\d{4})(\d{2})(\d{2})", cdate)
    fecha_pdf = f"{m_date.group(1)}-{m_date.group(2)}-{m_date.group(3)}" if m_date else None

    # Presentación: Manifiesto Electoral (PDF pp. 7-25)
    pres_paras: list[list[str]] = []
    cur_p: list[str] = []
    prev_y = -1.0
    prev_pno = -1
    for pno in range(7, 26):
        for r in agrupar_lineas_pagina(doc[pno - 1]):
            t = r["text"]
            if pno == 7 and t.upper() == "MANIFIESTO ELECTORAL":
                continue
            is_h = "Arial-Bold" in r["font"] and r["size"] >= 12.0
            dy = (r["y0"] - prev_y) if prev_pno == pno else 999
            is_indent = r["x0"] >= 110
            if is_h:
                if cur_p:
                    pres_paras.append(cur_p)
                    cur_p = []
                pres_paras.append([limpiar_espacios(t)])
            elif cur_p and (is_indent or dy > 22):
                pres_paras.append(cur_p)
                cur_p = [t]
            else:
                cur_p.append(t)
            prev_y = r["y0"]
            prev_pno = pno
    if cur_p:
        pres_paras.append(cur_p)
    presentacion_texto = "\n\n".join(limpiar_espacios(unir_lineas(p)) for p in pres_paras if p)

    bloques = [{"id": bid, "titulo": tit, "lema": lema, "cita": "", "intro": "", "pagina": pag} for bid, tit, lema, pag, _ in BLOQUES_META]

    # Extraer cuerpo pp. 26..total_pags
    events: list[dict] = []
    cur_bloque = 1
    prev_row = None
    prev_pno = -1

    # Buffer de líneas de cabecera multilínea o párrafo/viñeta
    cur_item: dict | None = None

    def flush():
        nonlocal cur_item
        if cur_item is None:
            return
        if cur_item["kind"] == "bullet" and cur_item["subs"]:
            main_txt = limpiar_espacios(re.sub(r"^[•●■▪∗\-]+\s*", "", unir_lineas(cur_item["lineas"])))
            subs = [limpiar_espacios(re.sub(r"^[•●■▪∗\-]+\s*", "", unir_lineas(s))).rstrip(".;,") for s in cur_item["subs"]]
            subs = [s for s in subs if s]
            if subs:
                txt = f"{main_txt.rstrip(':')} : {'; '.join(subs)}.".replace(" :", ":")
            else:
                txt = main_txt
            events.append({**cur_item, "texto": txt})
        else:
            txt = limpiar_espacios(unir_lineas(cur_item["lineas"]))
            if txt:
                events.append({**cur_item, "texto": txt})
        cur_item = None

    for pno in range(26, total_pags + 1):
        rows = agrupar_lineas_pagina(doc[pno - 1])
        for r in rows:
            t = r["text"]
            font = r["font"]
            size = r["size"]
            same_p = pno == prev_pno
            dy = (r["y0"] - prev_row["y0"]) if (same_p and prev_row) else 999

            # Capítulo romano (Arial-BoldMT 16.0)
            if "Arial-BoldMT" in font and size >= 15.0:
                m_rom = re.match(r"^([IVX]+)\.\s*(.+)", t)
                if m_rom:
                    bid = roman_a_int(m_rom.group(1))
                    if bid:
                        flush()
                        cur_bloque = bid
                        cur_item = {"kind": "chap", "bloque": cur_bloque, "pagina": pno, "lineas": [m_rom.group(2)]}
                        prev_row, prev_pno = r, pno
                        continue
                if cur_item and cur_item["kind"] == "chap" and same_p and dy < 32:
                    cur_item["lineas"].append(t)
                    prev_row, prev_pno = r, pno
                    continue

            # Sección principal (Arial-BoldItalicMT 14.0)
            if "Arial-BoldItalicMT" in font and size >= 13.5:
                if cur_item and cur_item["kind"] == "tema" and same_p and dy < 28:
                    cur_item["lineas"].append(t)
                else:
                    flush()
                    cur_item = {"kind": "tema", "bloque": cur_bloque, "pagina": pno, "lineas": [t]}
                prev_row, prev_pno = r, pno
                continue

            # Subtítulo de sección (Arial-BoldMT 12.0 o TimesNewRomanPS-BoldItalicMT 12.0 en x0 < 95)
            is_sec_head = ("Arial-BoldMT" in font and 11.5 <= size <= 13.5) or (
                "TimesNewRomanPS-BoldItalic" in font and r["x0"] < 96 and len(t) <= 85 and not t.endswith(",")
            )
            if is_sec_head:
                if cur_item and cur_item["kind"] == "head" and same_p and dy < 24:
                    cur_item["lineas"].append(t)
                else:
                    flush()
                    cur_item = {"kind": "head", "bloque": cur_bloque, "pagina": pno, "lineas": [t]}
                prev_row, prev_pno = r, pno
                continue

            if cur_item and cur_item["kind"] in ("chap", "tema", "head"):
                flush()

            # Bullets SymbolMT
            is_sym = "Symbol" in r["first_font"]
            sym_char = r["first_text"][:1] if r["first_text"] else ""
            is_top_bullet = is_sym and sym_char == "•" and r["x0"] < 145
            is_sub_bullet = (is_sym and (sym_char == "∗" or r["x0"] >= 145)) or (r["x0"] >= 145 and re.match(r"^[•∗\-]\s+", t))
            is_dash_bullet = bool(re.match(r"^[•∗]\s+", t)) and not is_sym

            if is_sub_bullet:
                if cur_item and cur_item["kind"] == "bullet":
                    cur_item["subs"].append([t])
                else:
                    flush()
                    cur_item = {"kind": "bullet", "bloque": cur_bloque, "pagina": pno, "lineas": [t], "subs": []}
                prev_row, prev_pno = r, pno
                continue

            if is_top_bullet or is_dash_bullet:
                flush()
                cur_item = {"kind": "bullet", "bloque": cur_bloque, "pagina": pno, "lineas": [t], "subs": []}
                prev_row, prev_pno = r, pno
                continue

            # Continuación o nuevo párrafo
            prev_period = prev_row is not None and prev_row["text"].rstrip().endswith((".", ":", "!", "?"))
            prev_short = prev_row is not None and prev_row["x1"] < 475
            if cur_item and cur_item["kind"] == "bullet":
                if cur_item["subs"] and (r["x0"] >= 145 or (same_p and dy < 20)):
                    cur_item["subs"][-1].append(t)
                    prev_row, prev_pno = r, pno
                    continue
                if r["x0"] >= 115 and not (dy > 24 and prev_period) and not (same_p and dy > 22 and r["x0"] < 130 and prev_period):
                    cur_item["lineas"].append(t)
                    prev_row, prev_pno = r, pno
                    continue
                flush()

            # Párrafo normal: primera línea sangrada (~120) o salto vertical > 22 con cierre previo
            is_new_para = (
                cur_item is None
                or (r["x0"] >= 114 and dy > 16)
                or (same_p and dy > 22 and (prev_period or prev_short))
            )
            if is_new_para:
                flush()
                cur_item = {"kind": "para", "bloque": cur_bloque, "pagina": pno, "lineas": [t], "subs": []}
            else:
                cur_item["lineas"].append(t)
            prev_row, prev_pno = r, pno
    flush()

    secciones: list[dict] = []
    medidas: list[dict] = []
    sec_counts = {bid: 0 for bid, *_ in BLOQUES_META}
    n_counter = 0
    cur_tema = ""
    cur_sec: dict | None = None
    seen_measure = False
    cur_b = 0

    def new_sec(b_id: int, tit: str, pno: int) -> dict:
        sec_counts[b_id] += 1
        sid = f"{b_id}.{sec_counts[b_id]}"
        s = {"id": sid, "bloque": b_id, "titulo": tit, "tituloFrase": tit, "intro": "", "pagina": pno, "subapartados": []}
        secciones.append(s)
        return s

    def idx_subapartado(sec: dict, tit: str | None) -> int | None:
        if not tit or tit.lower() == sec["titulo"].lower():
            return None
        for i, sa in enumerate(sec["subapartados"]):
            if sa["titulo"] == tit:
                return i
        sec["subapartados"].append({"titulo": tit, "intro": ""})
        return len(sec["subapartados"]) - 1

    PROPUESTA_RE = re.compile(
        r"\b(?:se\s+(?:creará|crearán|fomentará|potenciará|establecerá|establecerán|modificará|ampliará|impulsará|desarrollará|desarrollarán|adoptará|aplicará|facilitará|reforzará|regulará|modernizará|revisará|mejorará|dotará|mantendrá|promoverá|garantizará|asegurará|implantará|destinará|incrementará|reducirá|priorizará|realizará|elaborará|reformará|propondrá|presentará|promulgará|aprobará|iniciará|extenderá|profundizará|culminará|completará|consolidará|acometerá|proseguirá|apoyará|defenderá|limitará|simplificará|incentivará|construirá|construirán)|(?:impulsaremos|fomentaremos|desarrollaremos|potenciaremos|estableceremos|crearemos|garantizaremos|aseguraremos|aplicaremos|apoyaremos|promoveremos|reformaremos|proponemos|nos proponemos|mantendremos|abordaremos|seguiremos|ampliaremos|profundizaremos|continuaremos|facilitaremos|proseguiremos|favoreceremos|intensificaremos|defenderemos|atenderemos|mejoraremos|agilizaremos|perfeccionaremos|elaboraremos|remitiremos|constituiremos|introduciremos|culminaremos|concertaremos|reduciremos|incrementaremos|extenderemos|modernizaremos|regularemos|adaptaremos|protegeremos|construiremos|combatiremos|impulsaremos))\b",
        re.I,
    )
    SOLO_INTRO_RE = re.compile(
        r"(?:las siguientes|siguientes medidas|siguientes líneas|siguientes acciones|siguientes objetivos|siguientes reformas|siguientes iniciativas|siguientes actuaciones|siguientes criterios|siguientes ámbitos|siguientes compromisos|nos proponemos|proponemos|vamos a|para ello|en concreto|en este sentido|objetivos prioritarios|algunas de las más importantes serán|tomaremos las siguientes|para conseguir estos objetivos):\s*$|:\s*$",
        re.I,
    )

    def cat_de(b_id: int, sec_tit: str, txt: str) -> str:
        tl = f"{sec_tit}\n{txt}".lower()
        base = BLOQUES_META[b_id - 1][4]
        if b_id == 1:
            if any(k in tl for k in ("pensión", "pensiones", "jubilac", "seguridad social", "toledo", "viudedad", "no contributiv")):
                return "social"
            if any(k in tl for k in ("salud", "sanitari", "hospital", "centro de salud", "médic", "lista de espera", "atención primaria", "sida")):
                return "sanidad"
            if any(k in tl for k in ("educación", "escolar", "universid", "profesor", "beca", "logse", "formación profesional", "alumn")):
                return "educacion"
        elif b_id == 2:
            if any(k in tl for k in ("empleo", "contrato", "trabajo", "empresa", "salar", "escuelas taller")):
                return "empleo"
            if any(k in tl for k in ("vivienda", "alquiler")):
                return "vivienda"
            if any(k in tl for k in ("educa", "formación", "universi")):
                return "educacion"
            if any(k in tl for k in ("salud", "sida", "embaraz", "anticoncept")):
                return "sanidad"
            if any(k in tl for k in ("violencia", "malos tratos", "agresi", "código penal")):
                return "seguridad"
            if any(k in tl for k in ("maternidad", "paternidad", "familia", "conciliación")):
                return "familia"
        elif b_id == 3:
            if any(k in tl for k in ("natalidad", "parejas de hecho", "niño", "infancia", "familia", "menor")):
                return "familia"
            if any(k in tl for k in ("inmigrant", "extranjer", "refugiad", "asilo")):
                return "inmigracion"
            if any(k in tl for k in ("droga", "narcotráf")):
                return "seguridad"
            if any(k in tl for k in ("cooperación por el desarrollo", "ayuda al desarrollo", "ongd")):
                return "exterior"
        elif b_id == 4:
            if any(k in tl for k in ("cultura", "patrimonio", "autor", "televisión", "audiovisual", "deporte", "libro", "museo", "cine", "música")):
                return "identidad"
            if any(k in tl for k in ("consumidor",)):
                return "social"
            if any(k in tl for k in ("comercio", "turismo")):
                return "innovacion"
        elif b_id == 5:
            if any(k in tl for k in ("agua", "cuenca", "hidrául", "regad", "costas", "litoral", "embalse", "depuración")):
                return "infraestructuras"
            if any(k in tl for k in ("suelo", "bosque", "forest", "incendio", "biodiversidad", "flora", "fauna", "espacios naturales", "rural")):
                return "rural"
        elif b_id == 6:
            if any(k in tl for k in ("empleo", "paro")):
                return "empleo"
            if any(k in tl for k in ("agricult", "ganad", "pesca", "rural", "pac", "flota")):
                return "rural"
            if any(k in tl for k in ("comercio interior", "turismo", "pyme")):
                return "innovacion"
        elif b_id == 7:
            if any(k in tl for k in ("energía", "nuclear", "eléctric", "gas", "carbón", "renovable")):
                return "energia"
            if any(k in tl for k in ("exterior", "internacionaliz", "exportac", "icex")):
                return "exterior"
            if any(k in tl for k in ("economía social", "cooperativa", "empleo")):
                return "empleo"
        elif b_id == 8:
            if any(k in tl for k in ("telecomunic", "correos", "postal", "telefón", "telegraf")):
                return "innovacion"
        elif b_id == 9:
            if any(k in tl for k in ("justicia", "juez", "jueces", "tribunal", "penitenci", "jurado", "proceso")):
                return "justicia"
        elif b_id == 10:
            if any(k in tl for k in ("administración", "función pública", "funcionarios", "ventanilla")):
                return "administracion"
            if any(k in tl for k in ("autonom", "senado", "pacto local", "corporaciones locales", "ayuntamiento", "cohesión territorial")):
                return "territorio"
            if any(k in tl for k in ("protección civil", "emergenc")):
                return "emergencias"
        elif b_id == 12:
            if any(k in tl for k in ("fuerzas armadas", "defensa", "servicio militar", "militar", "otAN", "otan", "desarme", "armamento")):
                return "defensa"
        return base

    CIFRAS_PAT = [
        (r"medio\s+millón\s+(?:más\s+)?de\s+viviendas", "500.000 viviendas", "vivienda protegida", "compromiso de medio millón más de viviendas protegidas"),
        (r"400\.000\s+personas", "400.000 empleos", "creación de empleo", "incremento de empleo en 1995 citado como referencia"),
        (r"20\s+millones\s+de\s+habitantes", "20 millones", "población beneficiada", "alcance de actuaciones viarias en núcleos de más de 50.000 habitantes"),
        (r"0,7%\s+del\s+PIB", "0,7 % del PIB", "ayuda al desarrollo", "objetivo de cooperación internacional al desarrollo"),
        (r"65\s+años", "65 años", "edad jubilación", "referencia al sistema público de pensiones"),
    ]

    cifras_globales = []
    plazos_globales = []

    for ev in events:
        b_id = ev["bloque"]
        pno = ev["pagina"]
        txt = ev["texto"]
        kind = ev["kind"]

        if b_id != cur_b:
            cur_b = b_id
            cur_tema = ""
            cur_sec = None
            seen_measure = False

        if kind == "chap":
            continue
        if kind == "tema":
            cur_tema = txt.rstrip(".:")
            cur_sec = new_sec(b_id, cur_tema.capitalize() if cur_tema.isupper() else cur_tema, pno)
            seen_measure = False
            continue
        if kind == "head":
            tit_sec = txt.rstrip(".:")
            if tit_sec.isupper():
                tit_sec = tit_sec.capitalize()
            # Reemplazar la sección de tema vacía si todavía no recibió medidas ni intro
            if cur_sec is not None and not cur_sec["intro"] and cur_sec["titulo"].lower() == cur_tema.lower() and not any(m["seccion"] == cur_sec["id"] for m in medidas):
                cur_sec["titulo"] = tit_sec
                cur_sec["tituloFrase"] = tit_sec
                cur_sec["pagina"] = pno
            else:
                cur_sec = new_sec(b_id, tit_sec, pno)
            seen_measure = False
            continue

        if cur_sec is None:
            cur_sec = new_sec(b_id, BLOQUES_META[b_id - 1][1], pno)
            seen_measure = False

        if len(txt) < 18:
            continue

        if kind == "bullet" and not SOLO_INTRO_RE.search(txt):
            is_meas = True
        elif SOLO_INTRO_RE.search(txt) and len(txt) < 280:
            is_meas = False
        elif PROPUESTA_RE.search(txt) or (seen_measure and len(txt) >= 120):
            is_meas = True
        else:
            is_meas = False

        if is_meas:
            seen_measure = True
            n_counter += 1
            raw_clean = re.sub(r"^[•∗\-]+\s*", "", txt).strip()
            tit = titulo_desde_texto(raw_clean)
            cat = cat_de(b_id, cur_sec["titulo"], raw_clean)
            cifras = []
            for pat, val, unit, desc in CIFRAS_PAT:
                mc = re.search(pat, raw_clean, re.I)
                if mc:
                    ctx = mc.group(0)
                    if ctx not in cifras:
                        cifras.append(ctx)
                        cifras_globales.append({"valor": val, "unidad": unit, "texto": desc, "contexto": ctx, "medida": n_counter})
            plazo = None
            tl = raw_clean.lower()
            for p_pat, p_lbl in [
                (r"próxima legislatura|próximos cuatro años|cuatro años|durante la legislatura", "Legislatura (4 años)"),
                (r"antes del año 2000|en el año 2000|horizonte 2000", "Horizonte 2000"),
                (r"inmediata|inmediatamente|de forma inmediata|urgente", "Inmediata"),
                (r"progresivamente|paulatina|gradual|a medio plazo", "Progresivo / medio plazo"),
            ]:
                if re.search(p_pat, tl):
                    plazo = p_lbl
                    plazos_globales.append({"plazo": p_lbl, "texto": tit, "medida": n_counter})
                    break
            deroga = None
            if "derog" in tl:
                md = re.search(r"derog\w+\s+(?:de(?:l| la)?\s+)?([^,.;]{5,65})", raw_clean, re.I)
                if md:
                    deroga = md.group(1).strip()

            busq = f"{tit}\n{raw_clean}"
            medidas.append({
                "n": n_counter,
                "bloque": b_id,
                "seccion": cur_sec["id"],
                "pagina": pno,
                "subapartado": idx_subapartado(cur_sec, cur_tema.capitalize() if cur_tema.isupper() else cur_tema) if cur_tema else None,
                "titulo": tit,
                "tituloFrase": tit,
                "texto": raw_clean,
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
            cur_sec["intro"] = (cur_sec["intro"] + "\n\n" + txt).strip()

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
        "programa": "España en positivo",
        "subtitulo": "Programa electoral para las elecciones generales del 3 de marzo de 1996",
        "elecciones": "Elecciones generales · 3 de marzo de 1996",
        "pdf": "/programas/psoe-programa-3m-1996.pdf",
        "fuentePdf": FUENTE_PDF,
        "paginas": total_pags,
        "fechaPdf": fecha_pdf,
        "unidadMedida": "medida",
        "unidadMedidas": "medidas",
        "observaciones": [
            f"El texto se extrae directamente del PDF oficial del PSOE ({total_pags} páginas, texto seleccionable nativo).",
            f"Tras el Manifiesto Electoral inicial (pp. 7-25) incluido en la presentación, el programa se divide en 12 capítulos romanos y {len(secciones)} apartados sin numeración correlativa: aquí se extraen {len(medidas)} medidas y compromisos numerados del 1 al {len(medidas)}.",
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
        print("Uso: python scripts/extract_psoe_1996.py <pdf> <salida.json> [--depurar <volcado.txt>]")
        sys.exit(1)
    pdf_path, out_path = sys.argv[1], sys.argv[2]
    depurar = sys.argv[sys.argv.index("--depurar") + 1] if "--depurar" in sys.argv else None
    data = construir(pdf_path)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {out_path}: {len(data['bloques'])} bloques, {len(data['secciones'])} secciones, {len(data['medidas'])} medidas, {len(data['cifras'])} cifras, {len(data['plazos'])} plazos")
    if depurar:
        lines = ["=== PRESENTACION ===", data["presentacion"]["texto"][:3000], "\n=== MEDIDAS ==="]
        for m in data["medidas"]:
            lines.append(f"#{m['n']} [B{m['bloque']} S{m['seccion']} p.{m['pagina']} cat={m['categoria']}] {m['titulo']}\n  {m['texto']}\n")
        Path(depurar).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
