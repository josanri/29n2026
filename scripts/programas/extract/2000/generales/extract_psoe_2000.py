"""Extrae el programa del PSOE («Lo próximo» / Programa Electoral Elecciones Generales 2000, Joaquín Almunia) del 12 de marzo de 2000.

El PDF oficial (94 páginas, texto nativo seleccionable):
- Página 1: cubierta.
- Página 2: índice general (se omite).
- Páginas 3-8: Presentación (firmada por Joaquín Almunia, hasta p. 8).
- Páginas 9-94: 15 bloques temáticos (capítulo 1 + apartados 1.1..1.11 + capítulos 2..4),
  con viñetas `Symbol •` y subviñetas `Wingdings` normalizadas.

Uso: python scripts/extract_psoe_2000.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    "medio-", "ibero-", "hispano-", "tele-", "euro-",
)

BLOQUES_META = [
    (1, "Educación, ciencia, tecnología y cultura", "Una sociedad con futuro", 9, "educacion"),
    (2, "Mujeres: compartir la familia, el trabajo y el poder", "", 16, "social"),
    (3, "Gente joven, protagonista de un siglo joven", "", 19, "familia"),
    (4, "Mayor compromiso con la gente mayor", "", 24, "social"),
    (5, "Apoyo a las familias: compartir socialmente las responsabilidades", "", 28, "familia"),
    (6, "La salud de los ciudadanos: servicios de más calidad para garantizar la igualdad", "", 31, "sanidad"),
    (7, "Calidad de vida: un compromiso con los hombres y mujeres de hoy y de mañana", "", 35, "energia"),
    (8, "Seguros para ser libres", "", 45, "seguridad"),
    (9, "Trabajo y formación para todos", "", 52, "empleo"),
    (10, "Más empresas, más competencia, más respeto al consumidor", "", 57, "innovacion"),
    (11, "Presentes en un mundo abierto", "", 62, "exterior"),
    (12, "La economía al servicio de todos", "", 68, "fiscalidad"),
    (13, "Que nadie se quede atrás", "", 74, "social"),
    (14, "Un proyecto para España", "", 79, "territorio"),
    (15, "Más democracia, mejor democracia", "", 84, "democracia"),
]


def limpiar_espacios(texto: str) -> str:
    texto = texto.replace("\u00ad", "").replace("\u2010", "-")
    # Limpiar etiquetas cruzadas tipo (⇒ Empresa) o (• Democracia) del texto impreso
    texto = re.sub(r"\s*\(\s*[⇒•]\s*[^)]{1,60}\)\s*", " ", texto)
    texto = texto.replace("⇒", "").replace("•", "")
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
    raw_spans = []
    d = page.get_text("dict")
    for b in d.get("blocks", []):
        for l in b.get("lines", []):
            for s in l.get("spans", []):
                t = s["text"]
                if not t.strip():
                    continue
                col = s["color"]
                y0 = s["bbox"][1]
                # Filtrar cabeceras y pies de página grises o número centrado inferior
                if col in (0x808080, 0xc0c0c0) or y0 < 55 or y0 > 755:
                    continue
                is_sym_bullet = ("Symbol" in s["font"] and t.strip().startswith("•"))
                is_arrow = ("⇒" in t) or ("Symbol" in s["font"] and "⇒" in t)
                is_wing = "Wingdings" in s["font"] and s["bbox"][0] < 120
                span_txt = "•" if is_sym_bullet else ("∗" if is_wing else ("" if is_arrow else t))
                if not span_txt.strip() and not is_sym_bullet and not is_wing:
                    continue
                raw_spans.append({
                    "t": span_txt,
                    "x0": s["bbox"][0],
                    "y0": y0,
                    "x1": s["bbox"][2],
                    "font": s["font"],
                    "size": round(s["size"], 1),
                    "is_sym": is_sym_bullet,
                    "is_wing": is_wing,
                })
    raw_spans.sort(key=lambda sp: (sp["y0"], sp["x0"]))
    rows: list[dict] = []
    for sp in raw_spans:
        placed = False
        for cur in reversed(rows):
            if abs(sp["y0"] - cur["anchor_y"]) <= 5.2:
                cur["spans"].append(sp)
                if sp["size"] >= 9.0 and not sp["is_sym"] and not sp["is_wing"]:
                    cur["anchor_y"] = (cur["anchor_y"] + sp["y0"]) / 2 if cur["has_normal"] else sp["y0"]
                    cur["has_normal"] = True
                placed = True
                break
        if not placed:
            rows.append({
                "anchor_y": sp["y0"],
                "has_normal": sp["size"] >= 9.0 and not sp["is_sym"] and not sp["is_wing"],
                "spans": [sp],
            })
    for cur in rows:
        cur["spans"].sort(key=lambda s: s["x0"])
        txt = ""
        x1 = cur["spans"][0]["x0"]
        for s in cur["spans"]:
            gap = s["x0"] - x1
            sep = " " if txt and gap > 1.8 and not txt.endswith(" ") and not s["t"].startswith(" ") else ""
            if s["is_sym"] or s["is_wing"]:
                txt += ("" if not txt else sep) + s["t"] + " "
                x1 = max(x1, s["x1"])
            else:
                txt += sep + s["t"]
                x1 = max(x1, s["x1"])
        cur["text"] = txt.strip()
        cur["x0"] = cur["spans"][0]["x0"]
        cur["y0"] = cur["anchor_y"]
        cur["x1"] = max(s["x1"] for s in cur["spans"])
        non_b = [sp for sp in cur["spans"] if not sp["is_sym"] and not sp["is_wing"]]
        s0 = non_b[0] if non_b else cur["spans"][0]
        cur["font"] = s0["font"]
        cur["size"] = s0["size"]
        cur["is_sym"] = cur["spans"][0]["is_sym"]
        cur["is_wing"] = cur["spans"][0]["is_wing"]
    return [r for r in rows if r["text"]]


def es_cabecera_bloque(t: str) -> int | None:
    m = re.match(r"^(1(?:\.(\d+))?|([234]))\.\s+", t)
    if not m:
        return None
    if t.startswith("1. "):
        return 1
    if m.group(2):
        n = int(m.group(2))
        if 1 <= n <= 11:
            return n + 1
    if m.group(3):
        return 11 + int(m.group(3))
    return None


def construir(pdf_path: str) -> dict:
    doc = fitz.open(pdf_path)
    total_pags = len(doc)
    meta = doc.metadata or {}
    cdate = meta.get("creationDate", "")
    m_date = re.search(r"D:(\d{4})(\d{2})(\d{2})", cdate)
    fecha_pdf = f"{m_date.group(1)}-{m_date.group(2)}-{m_date.group(3)}" if m_date else None

    # Presentación: PDF pp. 3-8
    pres_paras: list[list[str]] = []
    cur_p: list[str] = []
    prev_y = -1.0
    prev_pno = -1
    for pno in range(3, 9):
        for r in agrupar_lineas_pagina(doc[pno - 1]):
            t = r["text"]
            if pno == 3 and t.upper() == "PRESENTACIÓN":
                continue
            dy = (r["y0"] - prev_y) if prev_pno == pno else 999
            if cur_p and (dy > 20 or len(cur_p[-1]) < 45):
                pres_paras.append(cur_p)
                cur_p = [t]
            else:
                cur_p.append(t)
            prev_y, prev_pno = r["y0"], pno
    if cur_p:
        pres_paras.append(cur_p)
    presentacion_texto = "\n\n".join(limpiar_espacios(unir_lineas(p)) for p in pres_paras if p)

    bloques = [{"id": bid, "titulo": tit, "lema": lema, "cita": "", "intro": "", "pagina": pag} for bid, tit, lema, pag, _ in BLOQUES_META]

    events: list[dict] = []
    cur_bloque = 1
    prev_row = None
    prev_pno = -1
    cur_item: dict | None = None

    def flush():
        nonlocal cur_item
        if cur_item is None:
            return
        if cur_item["kind"] == "bullet" and cur_item["subs"]:
            main_txt = limpiar_espacios(re.sub(r"^[•●■▪∗\-]+\s*", "", unir_lineas(cur_item["lineas"])))
            subs = [limpiar_espacios(re.sub(r"^[•●■▪∗\-]+\s*", "", unir_lineas(s))) for s in cur_item["subs"]]
            subs = [s for s in subs if s]
            # Si hay múltiples subviñetas completas, promover cada una como medida propia con contexto en subapartado
            if len(subs) >= 2 or (subs and len(subs[0]) >= 55):
                sub_lbl = titulo_desde_texto(main_txt) if main_txt else None
                for s in subs:
                    s_txt = s if s.endswith((".", "!", "?")) else s.rstrip(",;:") + "."
                    events.append({**cur_item, "kind": "bullet", "texto": s_txt, "sub_label": sub_lbl})
            elif subs:
                subs_c = [s.rstrip(".;,") for s in subs]
                txt = f"{main_txt.rstrip(':')} : {'; '.join(subs_c)}.".replace(" :", ":")
                events.append({**cur_item, "texto": txt})
            elif main_txt:
                events.append({**cur_item, "texto": main_txt})
        else:
            txt = limpiar_espacios(unir_lineas(cur_item["lineas"]))
            if txt:
                events.append({**cur_item, "texto": txt})
        cur_item = None

    for pno in range(9, total_pags + 1):
        rows = agrupar_lineas_pagina(doc[pno - 1])
        for r in rows:
            t = r["text"]
            font = r["font"]
            size = r["size"]
            same_p = pno == prev_pno
            dy = (r["y0"] - prev_row["y0"]) if (same_p and prev_row) else 999

            # Capítulo / bloque (Arial-BoldMT >= 13.5)
            if "Arial-BoldMT" in font and size >= 13.5:
                bid = es_cabecera_bloque(t)
                if bid:
                    flush()
                    cur_bloque = bid
                    cur_item = {"kind": "chap", "bloque": cur_bloque, "pagina": pno, "lineas": [t]}
                    prev_row, prev_pno = r, pno
                    continue
                if cur_item and cur_item["kind"] == "chap" and same_p and dy < 24:
                    cur_item["lineas"].append(t)
                    prev_row, prev_pno = r, pno
                    continue

            # Subtítulos cortos en Arial-BoldMT (ALL CAPS) o Arial-BoldItalicMT 12.0 (corto)
            alpha = [c for c in t if c.isalpha()]
            is_caps = bool(alpha) and sum(1 for c in alpha if c.isupper()) / len(alpha) >= 0.85
            is_bold_head = (
                "Arial-BoldMT" in font and 11.0 <= size <= 13.0 and is_caps and len(t) <= 80 and not t.endswith((",", ":"))
            ) or (
                "Arial-BoldItalicMT" in font and len(t) <= 80 and not t.endswith(",")
            ) or (
                "Arial-BoldMT" in font and 11.0 <= size <= 13.0 and len(t) <= 55 and re.match(r"^(?:Deporte para todos|La dimensión social|Infraestructuras de transportes)\.?$", t, re.I)
            )
            if is_bold_head:
                if cur_item and cur_item["kind"] == "head" and same_p and dy < 20:
                    cur_item["lineas"].append(t)
                else:
                    flush()
                    cur_item = {"kind": "head", "bloque": cur_bloque, "pagina": pno, "lineas": [t]}
                prev_row, prev_pno = r, pno
                continue

            if cur_item and cur_item["kind"] in ("chap", "head"):
                flush()

            if r["is_wing"]:
                if cur_item and cur_item["kind"] == "bullet":
                    cur_item["subs"].append([t])
                else:
                    flush()
                    cur_item = {"kind": "bullet", "bloque": cur_bloque, "pagina": pno, "lineas": [t], "subs": []}
                prev_row, prev_pno = r, pno
                continue

            if r["is_sym"] or re.match(r"^[-•]\s+", t):
                flush()
                cur_item = {"kind": "bullet", "bloque": cur_bloque, "pagina": pno, "lineas": [t], "subs": []}
                prev_row, prev_pno = r, pno
                continue

            prev_period = prev_row is not None and prev_row["text"].rstrip().endswith((".", ":", "!", "?"))
            prev_short = prev_row is not None and prev_row["x1"] < 460
            if cur_item and cur_item["kind"] == "bullet":
                if cur_item["subs"] and (r["x0"] >= 110 or (same_p and dy < 18)):
                    cur_item["subs"][-1].append(t)
                    prev_row, prev_pno = r, pno
                    continue
                if r["x0"] >= 96 and not (same_p and dy > 22 and prev_period):
                    cur_item["lineas"].append(t)
                    prev_row, prev_pno = r, pno
                    continue
                flush()

            is_new_para = (
                cur_item is None
                or (same_p and dy > 21 and (prev_period or prev_short))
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
    cur_b = 0
    cur_sec: dict | None = None
    seen_measure = False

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
        r"\b(?:se\s+(?:creará|crearán|fomentará|potenciará|establecerá|establecerán|modificará|ampliará|impulsará|desarrollará|desarrollarán|adoptará|aplicará|facilitará|reforzará|regulará|modernizará|revisará|mejorará|dotará|mantendrá|promoverá|garantizará|asegurará|implantará|destinará|incrementará|reducirá|priorizará|realizará|elaborará|reformará|propondrá|presentará|promulgará|aprobará|iniciará|extenderá|profundizará|culminará|completará|consolidará|acometerá|proseguirá|apoyará|defenderá|limitará|simplificará|incentivará)|(?:impulsaremos|fomentaremos|desarrollaremos|potenciaremos|estableceremos|crearemos|garantizaremos|aseguraremos|aplicaremos|apoyaremos|promoveremos|reformaremos|proponemos|nos proponemos|mantendremos|abordaremos|seguiremos|ampliaremos|profundizaremos|continuaremos|facilitaremos|proseguiremos|favoreceremos|intensificaremos|defenderemos|atenderemos|mejoraremos|agilizaremos|perfeccionaremos|elaboraremos|remitiremos|constituiremos|introduciremos|culminaremos|concertaremos|reduciremos|incrementaremos|extenderemos|modernizaremos|regularemos|adaptaremos|protegeremos|trabajaremos|dotaremos|pondremos en marcha))\b",
        re.I,
    )
    SOLO_INTRO_RE = re.compile(
        r"(?:las siguientes|siguientes medidas|siguientes líneas|siguientes acciones|siguientes objetivos|siguientes reformas|siguientes iniciativas|siguientes actuaciones|nos proponemos|proponemos|vamos a|para ello|en concreto|es necesario|incluirá):\s*$|:\s*$",
        re.I,
    )

    def cat_de(b_id: int, sec_tit: str, txt: str) -> str:
        tl = f"{sec_tit}\n{txt}".lower()
        base = BLOQUES_META[b_id - 1][4]
        if b_id == 1:
            if any(k in tl for k in ("cultura", "patrimonio", "autor", "televisión", "audiovisual", "cine", "iberoamericano", "lenguas")):
                return "identidad"
            if any(k in tl for k in ("ciencia", "tecnolog", "sociedad de la información", "innovac", "i+d", "internet")):
                return "innovacion"
        elif b_id == 2:
            if any(k in tl for k in ("empleo", "salario", "trabajo", "empresa")):
                return "empleo"
            if any(k in tl for k in ("concilia", "maternidad", "paternidad", "guardería", "infancia")):
                return "familia"
            if any(k in tl for k in ("violencia", "malos tratos")):
                return "seguridad"
        elif b_id == 3:
            if any(k in tl for k in ("empleo", "contrato", "trabajo")):
                return "empleo"
            if any(k in tl for k in ("vivienda", "alquiler")):
                return "vivienda"
            if any(k in tl for k in ("educa", "beca", "universid")):
                return "educacion"
        elif b_id == 7:
            if any(k in tl for k in ("transporte", "ferrocarril", "carretera", "alta velocidad", "autopista", "agua", "hidrául")):
                return "infraestructuras"
            if any(k in tl for k in ("rural", "agrari", "pesca", "agricult")):
                return "rural"
            if any(k in tl for k in ("turismo",)):
                return "innovacion"
            if any(k in tl for k in ("vivienda", "ciudad", "urbano")):
                return "vivienda"
            if any(k in tl for k in ("deporte",)):
                return "identidad"
        elif b_id == 8:
            if any(k in tl for k in ("seguridad vial", "tráfico")):
                return "seguridad"
            if any(k in tl for k in ("protección civil", "emergenc")):
                return "emergencias"
            if any(k in tl for k in ("seguridad laboral", "siniestralidad")):
                return "empleo"
            if any(k in tl for k in ("seguridad social", "pension")):
                return "social"
        elif b_id == 10:
            if any(k in tl for k in ("consumidor",)):
                return "social"
            if any(k in tl for k in ("empleo", "economía social")):
                return "empleo"
        elif b_id == 11:
            if any(k in tl for k in ("defensa", "fuerzas armadas", "servicio militar")):
                return "defensa"
        elif b_id == 12:
            if any(k in tl for k in ("empleo", "cotizaciones sociales")):
                return "empleo"
            if any(k in tl for k in ("presupuest", "gasto público")):
                return "administracion"
        elif b_id == 13:
            if any(k in tl for k in ("inmigrant", "extranjer", "asilo")):
                return "inmigracion"
            if any(k in tl for k in ("barrio", "vivienda")):
                return "vivienda"
        elif b_id == 14:
            if any(k in tl for k in ("europa", "unión europea")):
                return "exterior"
        elif b_id == 15:
            if any(k in tl for k in ("justicia", "juez", "judicial", "fiscal")):
                return "justicia"
            if any(k in tl for k in ("administraci", "función pública")):
                return "administracion"
            if any(k in tl for k in ("rtve", "medios")):
                return "identidad"
        return base

    CIFRAS_PAT = [
        (r"200\.000\s+apartamentos", "200.000 apartamentos", "vivienda joven", "parque de viviendas en alquiler para jóvenes al término de la legislatura"),
        (r"22\s+alumnos\s+por\s+aula", "22 alumnos", "ratio por aula", "número máximo de alumnos por aula"),
        (r"20\.000\s+millones|100\.000\s+millones", "inversión", "recursos públicos", "dotación financiera citada en el programa"),
        (r"0,7%\s+del\s+PIB|0,7\s*%", "0,7 % del PIB", "ayuda al desarrollo", "compromiso de cooperación al desarrollo"),
        (r"500\.000|medio\s+millón", "500.000", "volumen objetivo", "cifra objetivo citada en la propuesta"),
        (r"100%\s+|cien\s+por\s+cien", "100 %", "cobertura", "objetivo de cobertura universal"),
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
            cur_sec = None
            seen_measure = False

        if kind == "chap":
            continue
        if kind == "head":
            tit_sec = txt.rstrip(".:")
            if tit_sec.isupper():
                tit_sec = tit_sec.capitalize()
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
        elif PROPUESTA_RE.search(txt) or (seen_measure and len(txt) >= 125):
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
                (r"próxima legislatura|próximos cuatro años|cuatro años|durante la legislatura|a lo largo de la legislatura", "Legislatura (4 años)"),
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
                "subapartado": idx_subapartado(cur_sec, ev.get("sub_label")),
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
        "programa": "Programa Electoral 2000",
        "subtitulo": "Programa electoral para las elecciones generales del 12 de marzo de 2000",
        "elecciones": "Elecciones generales · 12 de marzo de 2000",
        "pdf": "/programas/psoe-programa-12m-2000.pdf",
        "fuentePdf": FUENTE_PDF,
        "paginas": total_pags,
        "fechaPdf": fecha_pdf,
        "unidadMedida": "medida",
        "unidadMedidas": "medidas",
        "observaciones": [
            f"El texto se extrae directamente del PDF oficial del PSOE ({total_pags} páginas, texto seleccionable nativo).",
            f"Tras el índice (p. 2) y la Presentación firmada por Joaquín Almunia (pp. 3-8), el programa se despliega en 15 bloques temáticos (Educación y Cultura, 1.1..1.11 y capítulos 2..4): aquí se extraen {len(medidas)} medidas y compromisos numerados del 1 al {len(medidas)}.",
        ],
        "presentacion": {"titulo": "Presentación", "texto": presentacion_texto},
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
        print("Uso: python scripts/extract_psoe_2000.py <pdf> <salida.json> [--depurar <volcado.txt>]")
        sys.exit(1)
    pdf_path, out_path = sys.argv[1], sys.argv[2]
    depurar = sys.argv[sys.argv.index("--depurar") + 1] if "--depurar" in sys.argv else None
    data = construir(pdf_path)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {out_path}: {len(data['bloques'])} bloques, {len(data['secciones'])} secciones, {len(data['medidas'])} medidas, {len(data['cifras'])} cifras, {len(data['plazos'])} plazos")
    if depurar:
        lines = ["=== MEDIDAS ==="]
        for m in data["medidas"]:
            lines.append(f"#{m['n']} [B{m['bloque']} S{m['seccion']} p.{m['pagina']} cat={m['categoria']}] {m['titulo']}\n  {m['texto']}\n")
        Path(depurar).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
