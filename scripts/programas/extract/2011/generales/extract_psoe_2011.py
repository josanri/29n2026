"""Extrae el programa del PSOE («Pelea por lo que quieres» / Ganar el futuro, Rubalcaba) del 20 de noviembre de 2011.

El PDF oficial (150 páginas, texto nativo seleccionable):
- Página 1: cubierta.
- Páginas 2-5: Índice.
- Páginas 6-10: Parte I («Un programa electoral para ganar el futuro»), recogida en `presentacion`.
- Páginas 11-150: Cuatro grandes bloques romanos (II..V):
  - II. Una economía sana y competitiva (pp. 12-53)
  - III. Lo urgente, el empleo (pp. 55-74)
  - IV. La igualdad del siglo XXI es la igualdad de oportunidades (pp. 76-118)
  - V. Democracia (pp. 120-150)
  con epígrafes en rojo (`0xff0000`), subepígrafes en cursiva (`Arial-ItalicMT`) y viñetas
  `Calibri -‐` / `Symbol •`.

Uso: python scripts/extract_psoe_2011.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    "medio-", "ibero-", "hispano-", "tele-", "euro-", "psico-", "eco-", "público-",
)

BLOQUES_META = [
    (1, "Una economía sana y competitiva", "", 12, "fiscalidad"),
    (2, "Lo urgente, el empleo", "", 55, "empleo"),
    (3, "La igualdad del siglo XXI es la igualdad de oportunidades", "", 76, "social"),
    (4, "Democracia", "", 120, "democracia"),
]

CHAP_PAGES = {12: 1, 55: 2, 76: 3, 120: 4}


def limpiar_espacios(texto: str) -> str:
    texto = texto.replace("\u00ad", "").replace("\u2010", "-").replace("\uf0b7", "").replace("•", "")
    texto = re.sub(r"^o\s+", "", texto)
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
                y0 = s["bbox"][1]
                col = s["color"]
                # Filtrar cabeceras blancas (y0 < 35 o portadillas blancas) y pie de página (- N -)
                if col == 0xffffff or y0 < 35 or y0 > 760:
                    continue
                is_sym = "Symbol" in s["font"] and (t.strip() in ("•", "\uf0b7"))
                clean_t = t.replace("\u00ad", "").replace("\u2010", "-")
                is_cal_dash = "Calibri" in s["font"] and re.fullmatch(r"[-‐\s]+", clean_t.strip())
                raw_spans.append({
                    "t": "•" if is_sym else ("-" if is_cal_dash else t),
                    "x0": s["bbox"][0],
                    "y0": y0,
                    "x1": s["bbox"][2],
                    "font": s["font"],
                    "size": round(s["size"], 1),
                    "color": col,
                    "is_sym": is_sym,
                    "is_cal_dash": is_cal_dash,
                })
    raw_spans.sort(key=lambda sp: (sp["y0"], sp["x0"]))
    rows: list[dict] = []
    for sp in raw_spans:
        placed = False
        for cur in reversed(rows):
            if abs(sp["y0"] - cur["anchor_y"]) <= 4.8:
                cur["spans"].append(sp)
                if sp["size"] >= 8.5 and not sp["is_sym"]:
                    cur["anchor_y"] = (cur["anchor_y"] + sp["y0"]) / 2 if cur["has_normal"] else sp["y0"]
                    cur["has_normal"] = True
                placed = True
                break
        if not placed:
            rows.append({
                "anchor_y": sp["y0"],
                "has_normal": sp["size"] >= 8.5 and not sp["is_sym"],
                "spans": [sp],
            })
    for cur in rows:
        cur["spans"].sort(key=lambda s: s["x0"])
        txt = ""
        x1 = cur["spans"][0]["x0"]
        for s in cur["spans"]:
            gap = s["x0"] - x1
            sep = " " if txt and gap > 1.8 and not txt.endswith(" ") and not s["t"].startswith(" ") else ""
            if s["is_sym"] or s["is_cal_dash"]:
                txt += ("" if not txt else sep) + s["t"] + " "
                x1 = max(x1, s["x1"])
            else:
                txt += sep + s["t"]
                x1 = max(x1, s["x1"])
        cur["text"] = txt.strip()
        cur["x0"] = cur["spans"][0]["x0"]
        cur["y0"] = cur["anchor_y"]
        cur["x1"] = max(s["x1"] for s in cur["spans"])
        non_b = [sp for sp in cur["spans"] if not sp["is_sym"] and not sp["is_cal_dash"]]
        s0 = non_b[0] if non_b else cur["spans"][0]
        cur["font"] = s0["font"]
        cur["size"] = s0["size"]
        cur["color"] = s0["color"]
        cur["all_red"] = bool(non_b) and all(sp["color"] == 0xff0000 for sp in non_b)
        cur["all_italic"] = bool(non_b) and all("Italic" in sp["font"] for sp in non_b)
        cur["all_bold_black"] = bool(non_b) and all("Bold" in sp["font"] and sp["color"] != 0xff0000 for sp in non_b)
        cur["is_sym"] = cur["spans"][0]["is_sym"]
        cur["is_cal_dash"] = cur["spans"][0]["is_cal_dash"]
    return [r for r in rows if r["text"] and r["text"] not in (".", "-", "•")]


def construir(pdf_path: str) -> dict:
    doc = fitz.open(pdf_path)
    total_pags = len(doc)
    meta = doc.metadata or {}
    cdate = meta.get("creationDate", "")
    m_date = re.search(r"D:(\d{4})(\d{2})(\d{2})", cdate)
    fecha_pdf = f"{m_date.group(1)}-{m_date.group(2)}-{m_date.group(3)}" if m_date else None

    # Presentación: Parte I (PDF pp. 7-10)
    pres_paras: list[list[str]] = []
    cur_p: list[str] = []
    prev_y = -1.0
    prev_pno = -1
    for pno in range(7, 11):
        for r in agrupar_lineas_pagina(doc[pno - 1]):
            t = r["text"]
            if pno == 7 and t.startswith("I. "):
                continue
            dy = (r["y0"] - prev_y) if prev_pno == pno else 999
            if cur_p and dy > 19:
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
            main_txt = limpiar_espacios(re.sub(r"^[-•●■▪∗]+\s*", "", unir_lineas(cur_item["lineas"])))
            subs = [limpiar_espacios(re.sub(r"^[-•●■▪∗]+\s*", "", unir_lineas(s))) for s in cur_item["subs"]]
            subs = [s for s in subs if s]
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

    for pno in range(12, total_pags + 1):
        if pno in CHAP_PAGES:
            flush()
            cur_bloque = CHAP_PAGES[pno]
        if pno in (54, 75, 119):
            continue
        rows = agrupar_lineas_pagina(doc[pno - 1])
        for r in rows:
            t = r["text"]
            same_p = pno == prev_pno
            dy = (r["y0"] - prev_row["y0"]) if (same_p and prev_row) else 999

            # Saltar rótulo romano principal del bloque (II., III., IV., V.)
            if r["all_red"] and (re.match(r"^(?:II|III|IV|V)\.\s*$", t) or re.match(r"^(?:II|III|IV|V)\.\s+[A-ZÁÉÍÓÚÑ]", t) or t in ("UNA ECONOMÍA SANA Y COMPETITIVA", "LO URGENTE, EL EMPLEO", "LA IGUALDAD DEL SIGLO XXI ES LA IGUALDAD DE OPORTUNIDADES", "DEMOCRACIA")):
                prev_row, prev_pno = r, pno
                continue

            # Sección en rojo (0xff0000)
            if r["all_red"]:
                if cur_item and cur_item["kind"] == "head" and same_p and dy < 24:
                    cur_item["lineas"].append(t)
                else:
                    flush()
                    cur_item = {"kind": "head", "bloque": cur_bloque, "pagina": pno, "lineas": [t], "subs": []}
                prev_row, prev_pno = r, pno
                continue

            # Subapartado en cursiva corta o negrita negra corta
            if (r["all_italic"] or r["all_bold_black"]) and len(t) <= 85 and not t.endswith((",", ":")):
                if cur_item and cur_item["kind"] == "subhead" and same_p and dy < 20:
                    cur_item["lineas"].append(t)
                else:
                    flush()
                    cur_item = {"kind": "subhead", "bloque": cur_bloque, "pagina": pno, "lineas": [t], "subs": []}
                prev_row, prev_pno = r, pno
                continue

            if cur_item and cur_item["kind"] in ("head", "subhead"):
                flush()

            # Viñetas y subviñetas (incluye 'o ' de tercer nivel)
            is_top = r["is_cal_dash"] or (r["is_sym"] and r["x0"] < 96) or (re.match(r"^[-–—]\s+", t) and r["x0"] < 96)
            is_sub = (r["is_sym"] and r["x0"] >= 96) or (re.match(r"^(?:[-–—•]|o)\s+", t) and r["x0"] >= 96)

            if is_sub:
                if cur_item and cur_item["kind"] == "bullet":
                    cur_item["subs"].append([t])
                else:
                    flush()
                    cur_item = {"kind": "bullet", "bloque": cur_bloque, "pagina": pno, "lineas": [t], "subs": []}
                prev_row, prev_pno = r, pno
                continue

            if is_top:
                flush()
                cur_item = {"kind": "bullet", "bloque": cur_bloque, "pagina": pno, "lineas": [t], "subs": []}
                prev_row, prev_pno = r, pno
                continue

            prev_period = prev_row is not None and prev_row["text"].rstrip().endswith((".", ":", "!", "?"))
            prev_short = prev_row is not None and prev_row["x1"] < 460
            if cur_item and cur_item["kind"] == "bullet":
                if cur_item["subs"] and (r["x0"] >= 112 or (same_p and dy < 19)):
                    cur_item["subs"][-1].append(t)
                    prev_row, prev_pno = r, pno
                    continue
                if r["x0"] >= 95 and not (same_p and dy > 22 and prev_period):
                    cur_item["lineas"].append(t)
                    prev_row, prev_pno = r, pno
                    continue
                flush()

            is_new_para = (
                cur_item is None
                or (same_p and dy > 19 and (prev_period or prev_short))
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
    cur_sub: str | None = None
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
        r"\b(?:se\s+(?:creará|crearán|fomentará|potenciará|establecerá|establecerán|modificará|ampliará|impulsará|desarrollará|desarrollarán|adoptará|aplicará|facilitará|reforzará|regulará|modernizará|revisará|mejorará|dotará|mantendrá|promoverá|garantizará|asegurará|implantará|destinará|incrementará|reducirá|priorizará|realizará|elaborará|reformará|propondrá|presentará|promulgará|aprobará|iniciará|extenderá|profundizará|culminará|completará|consolidará|acometerá|proseguirá|apoyará|defenderá|limitará|simplificará|incentivará)|(?:impulsaremos|fomentaremos|desarrollaremos|potenciaremos|estableceremos|crearemos|garantizaremos|aseguraremos|aplicaremos|apoyaremos|promoveremos|reformaremos|proponemos|nos proponemos|mantendremos|abordaremos|seguiremos|ampliaremos|profundizaremos|continuaremos|facilitaremos|proseguiremos|favoreceremos|intensificaremos|defenderemos|atenderemos|mejoraremos|agilizaremos|perfeccionaremos|elaboraremos|remitiremos|constituiremos|introduciremos|culminaremos|concertaremos|reduciremos|incrementaremos|extenderemos|modernizaremos|regularemos|adaptaremos|protegeremos|trabajaremos|dotaremos|pondremos en marcha|aprobaremos))\b",
        re.I,
    )
    SOLO_INTRO_RE = re.compile(
        r"(?:las siguientes|siguientes medidas|siguientes líneas|siguientes acciones|siguientes objetivos|siguientes reformas|siguientes iniciativas|siguientes actuaciones|nos proponemos|proponemos|vamos a|para ello|en concreto|siguientes ejes|con este fin|en este sentido):\s*$|:\s*$",
        re.I,
    )

    def cat_de(b_id: int, sec_tit: str, sub_tit: str, txt: str) -> str:
        tl = f"{sec_tit}\n{sub_tit}\n{txt}".lower()
        base = BLOQUES_META[b_id - 1][4]
        if b_id == 1:
            if any(k in tl for k in ("innovac", "tecnolog", "sociedad de la información", "ciencia", "i+d", "digital")):
                return "innovacion"
            if any(k in tl for k in ("cultura", "contenidos digitales", "patrimonio")):
                return "identidad"
            if any(k in tl for k in ("cambio climático", "energía", "renovable", "sostenibilidad", "emision")):
                return "energia"
            if any(k in tl for k in ("rural", "agricult", "pesca", "litoral", "biodiversidad")):
                return "rural"
            if any(k in tl for k in ("vivienda", "hipotec", "embarg", "sobreendeudamiento")):
                return "vivienda"
            if any(k in tl for k in ("cohesión territorial", "infraestructuras", "transportes", "agua")):
                return "infraestructuras"
            if any(k in tl for k in ("empleo",)):
                return "empleo"
        elif b_id == 2:
            if any(k in tl for k in ("emprendedor", "pyme", "innovac")):
                return "innovacion"
        elif b_id == 3:
            if any(k in tl for k in ("educa", "universid", "beca", "profesor", "inglés", "formación profesional", "alumn")):
                return "educacion"
            if any(k in tl for k in ("salud", "sanidad", "sanitari", "deporte")):
                return "sanidad"
            if any(k in tl for k in ("familia", "infancia", "0-3 años", "menores")):
                return "familia"
            if any(k in tl for k in ("violencia de género", "malos tratos")):
                return "seguridad"
            if any(k in tl for k in ("inmigrac", "inmigrant", "extranjer")):
                return "inmigracion"
        elif b_id == 4:
            if any(k in tl for k in ("audiovisual", "memoria")):
                return "identidad"
            if any(k in tl for k in ("descentralización", "autonómic", "autonom", "ayuntamientos", "local")):
                return "territorio"
            if any(k in tl for k in ("administración pública", "función pública")):
                return "administracion"
            if any(k in tl for k in ("justicia", "juez", "judicial", "fiscal")):
                return "justicia"
            if any(k in tl for k in ("seguridad ciudadana", "terroris", "policía", "delincuenc", "vial")):
                return "seguridad"
            if any(k in tl for k in ("política exterior", "globalización", "cooperación", "desarrollo", "unión europea")):
                return "exterior"
            if any(k in tl for k in ("seguridad", "defensa", "fuerzas armadas", "militar")) and "exterior" in sec_tit.lower() or "nueva visión de la seguridad" in sec_tit.lower():
                return "defensa"
        return base

    CIFRAS_PAT = [
        (r"impuesto\s+a\s+las\s+transacciones\s+financieras", "ITF", "impuesto financiero", "impuesto a las transacciones financieras citado en el programa"),
        (r"0,7%\s+del\s+PIB|0,7%", "0,7 % del PIB", "cooperación al desarrollo", "compromiso de Ayuda Oficial al Desarrollo"),
        (r"2016", "2016", "Estrategia de Innovación", "extensión temporal hasta 2016"),
        (r"0-3\s+años|0 a 3 años", "0-3 años", "educación infantil", "extensión de la escolarización infantil"),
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
            cur_sub = None
            seen_measure = False

        if kind == "head":
            tit_sec = re.sub(r"^\d+(?:\.\d+)*\.?\s*", "", txt).rstrip(".:")
            cur_sec = new_sec(b_id, tit_sec, pno)
            cur_sub = None
            seen_measure = False
            continue

        if kind == "subhead":
            sub_t = txt.rstrip(".:")
            cur_sub = sub_t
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
        elif PROPUESTA_RE.search(txt) or (seen_measure and len(txt) >= 135):
            is_meas = True
        else:
            is_meas = False

        if is_meas:
            seen_measure = True
            n_counter += 1
            raw_clean = re.sub(r"^[-•∗]+\s*", "", txt).strip()
            tit = titulo_desde_texto(raw_clean)
            sub_lbl = ev.get("sub_label") or cur_sub
            cat = cat_de(b_id, cur_sec["titulo"], sub_lbl or "", raw_clean)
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
                (r"próxima legislatura|próximos cuatro años|cuatro años|durante la legislatura|hasta 2016", "Legislatura / Plan 2016"),
                (r"inmediata|inmediatamente|de forma inmediata|urgente|corto plazo", "Inmediata / Corto plazo"),
                (r"progresivamente|paulatina|gradual|medio plazo|largo plazo", "Progresivo / medio plazo"),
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
                "subapartado": idx_subapartado(cur_sec, sub_lbl),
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
        "programa": "Pelea por lo que quieres",
        "subtitulo": "Programa electoral para las elecciones generales del 20 de noviembre de 2011",
        "elecciones": "Elecciones generales · 20 de noviembre de 2011",
        "pdf": "/programas/psoe-programa-20n-2011.pdf",
        "fuentePdf": FUENTE_PDF,
        "paginas": total_pags,
        "fechaPdf": fecha_pdf,
        "unidadMedida": "medida",
        "unidadMedidas": "medidas",
        "observaciones": [
            f"El texto se extrae directamente del PDF oficial del PSOE ({total_pags} páginas, texto seleccionable nativo).",
            f"Tras el Índice (págs. 2-5) y la Parte I introductoria incluida en la presentación (págs. 7-10), los cuatro bloques programáticos (II a V) y sus {len(secciones)} epígrafes no numeran sus medidas de forma correlativa: aquí se recogen sus viñetas y párrafos de compromiso numerados del 1 al {len(medidas)} por su orden.",
        ],
        "presentacion": {"titulo": "Un programa electoral para ganar el futuro", "texto": presentacion_texto},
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
        print("Uso: python scripts/extract_psoe_2011.py <pdf> <salida.json> [--depurar <volcado.txt>]")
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
