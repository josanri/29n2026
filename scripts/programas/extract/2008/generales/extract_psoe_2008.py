"""Extrae el programa del PSOE («Motivos para creer», José Luis Rodríguez Zapatero) del 9 de marzo de 2008.

El PDF oficial (317 páginas, QuarkXPress 6.5, texto nativo seleccionable):
- Páginas 1-2: cubierta y guarda.
- Páginas 3-6: Índice.
- Páginas 7-15: Presentación («José Luis Rodríguez Zapatero»), recogida en `presentacion`.
- Páginas 16-20: Introducción de la Parte I (Empleo y Bienestar Social).
- Páginas 21-317: 8 capítulos distribuidos en tres partes (I, II, III), con epígrafes
  `1.1.`..`2.9.` como secciones y rótulos en `Univers-Black 10` como subapartados.

Uso: python scripts/extract_psoe_2008.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    "medio-", "ibero-", "hispano-", "tele-", "euro-", "psico-", "eco-",
)

BLOQUES_META = [
    (1, "Hacia el pleno empleo", "Empleo y bienestar social", 21, "empleo"),
    (2, "Fortalecer el sistema de bienestar", "Empleo y bienestar social", 49, "social"),
    (3, "Dinamizar nuestro modelo social", "Empleo y bienestar social", 79, "familia"),
    (4, "Financiar las políticas públicas manteniendo la estabilidad presupuestaria", "Empleo y bienestar social", 104, "fiscalidad"),
    (5, "Los motores de la modernización: capitalización de la economía, más competencia y mercados más eficientes", "Innovación, conocimiento y progreso sostenible", 115, "innovacion"),
    (6, "Progreso sostenible: el cambio climático, una oportunidad de futuro", "Innovación, conocimiento y progreso sostenible", 179, "energia"),
    (7, "Más democracia, más ciudadanía", "Libertad, convivencia y derechos en un mundo globalizado", 208, "democracia"),
    (8, "Una España más fuerte en un mundo más justo", "Libertad, convivencia y derechos en un mundo globalizado", 279, "exterior"),
]

CHAP_PAGES = {pag: bid for bid, _, _, pag, _ in BLOQUES_META}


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
    raw_spans = []
    d = page.get_text("dict")
    for b in d.get("blocks", []):
        for l in b.get("lines", []):
            for s in l.get("spans", []):
                t = s["text"]
                if not t.strip():
                    continue
                x0 = s["bbox"][0]
                y0 = s["bbox"][1]
                # Filtrar faldón lateral ("PROGRAMA ELECTORAL 2008") y número de página abajo
                if x0 < 105 or y0 > 790:
                    continue
                raw_spans.append({
                    "t": t,
                    "x0": x0,
                    "y0": y0,
                    "x1": s["bbox"][2],
                    "font": s["font"],
                    "size": round(s["size"], 1),
                    "color": s["color"],
                })
    raw_spans.sort(key=lambda sp: (sp["y0"], sp["x0"]))
    rows: list[dict] = []
    for sp in raw_spans:
        placed = False
        for cur in reversed(rows):
            if abs(sp["y0"] - cur["anchor_y"]) <= 4.5:
                cur["spans"].append(sp)
                if sp["size"] >= 8.5:
                    cur["anchor_y"] = (cur["anchor_y"] + sp["y0"]) / 2 if cur["has_normal"] else sp["y0"]
                    cur["has_normal"] = True
                placed = True
                break
        if not placed:
            rows.append({
                "anchor_y": sp["y0"],
                "has_normal": sp["size"] >= 8.5,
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
        s0 = cur["spans"][0]
        cur["font"] = s0["font"]
        cur["size"] = s0["size"]
        cur["color"] = s0["color"]
        cur["all_black"] = all("Black" in sp["font"] for sp in cur["spans"])
    return [r for r in rows if r["text"] and r["text"] != "."]


def leer_rango_intro(doc: fitz.Document, p_start: int, p_end: int) -> str:
    paras: list[list[str]] = []
    cur_p: list[str] = []
    prev_y = -1.0
    prev_pno = -1
    for pno in range(p_start, p_end + 1):
        for r in agrupar_lineas_pagina(doc[pno - 1]):
            t = r["text"]
            if r["color"] == 0xee3124 or (pno == p_start and "PRESENTACIÓN" in t.upper()):
                continue
            dy = (r["y0"] - prev_y) if prev_pno == pno else 999
            if cur_p and dy > 24:
                paras.append(cur_p)
                cur_p = [t]
            else:
                cur_p.append(t)
            prev_y, prev_pno = r["y0"], pno
    if cur_p:
        paras.append(cur_p)
    return "\n\n".join(limpiar_espacios(unir_lineas(p)) for p in paras if p)


def construir(pdf_path: str) -> dict:
    doc = fitz.open(pdf_path)
    total_pags = len(doc)
    meta = doc.metadata or {}
    cdate = meta.get("creationDate", "")
    m_date = re.search(r"D:(\d{4})(\d{2})(\d{2})", cdate)
    fecha_pdf = f"{m_date.group(1)}-{m_date.group(2)}-{m_date.group(3)}" if m_date else None

    presentacion_texto = leer_rango_intro(doc, 7, 15)
    bloques = [{"id": bid, "titulo": tit, "lema": lema, "cita": "", "intro": "", "pagina": pag} for bid, tit, lema, pag, _ in BLOQUES_META]
    bloques[0]["intro"] = leer_rango_intro(doc, 16, 20)
    bloques[4]["intro"] = leer_rango_intro(doc, 114, 114)
    bloques[6]["intro"] = leer_rango_intro(doc, 207, 207)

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
                sub_lbl = cur_item.get("sub_label") or titulo_desde_texto(main_txt)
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

    for pno in range(21, total_pags + 1):
        if pno in CHAP_PAGES:
            flush()
            cur_bloque = CHAP_PAGES[pno]
        if pno in (114, 207):
            continue
        rows = agrupar_lineas_pagina(doc[pno - 1])
        for r in rows:
            t = r["text"]
            same_p = pno == prev_pno
            dy = (r["y0"] - prev_row["y0"]) if (same_p and prev_row) else 999

            # Descartar rótulos rojos de Parte o Capítulo ya mapeados en BLOQUES_META
            if r["color"] == 0xee3124:
                prev_row, prev_pno = r, pno
                continue

            # Sección numerada (Univers-Black >= 10.5 o patrón ^\d+\.\d+)
            is_sec_head = (r["all_black"] and r["size"] >= 10.5 and (r["x0"] < 140 or re.match(r"^\d+\.\d+", t))) or (
                r["all_black"] and re.match(r"^\d+\.\d+(?:\.\d+)?\.\s+", t)
            )
            if is_sec_head:
                if cur_item and cur_item["kind"] == "head" and same_p and dy < 22:
                    cur_item["lineas"].append(t)
                else:
                    flush()
                    cur_item = {"kind": "head", "bloque": cur_bloque, "pagina": pno, "lineas": [t], "subs": []}
                prev_row, prev_pno = r, pno
                continue

            # Subapartado Univers-Black 10.0
            is_subhead = r["all_black"] and r["size"] <= 10.2 and r["x0"] < 145
            if is_subhead:
                if cur_item and cur_item["kind"] == "subhead" and same_p and dy < 20:
                    cur_item["lineas"].append(t)
                else:
                    flush()
                    cur_item = {"kind": "subhead", "bloque": cur_bloque, "pagina": pno, "lineas": [t], "subs": []}
                prev_row, prev_pno = r, pno
                continue

            if cur_item and cur_item["kind"] in ("head", "subhead"):
                flush()

            # Subviñetas (x0 >= 165 con '- ')
            is_dash = bool(re.match(r"^[-–—]\s+", t))
            if is_dash and r["x0"] >= 165:
                if cur_item and cur_item["kind"] == "bullet":
                    cur_item["subs"].append([t])
                else:
                    flush()
                    cur_item = {"kind": "bullet", "bloque": cur_bloque, "pagina": pno, "lineas": [t], "subs": []}
                prev_row, prev_pno = r, pno
                continue

            if is_dash:
                flush()
                cur_item = {"kind": "bullet", "bloque": cur_bloque, "pagina": pno, "lineas": [t], "subs": []}
                prev_row, prev_pno = r, pno
                continue

            prev_period = prev_row is not None and prev_row["text"].rstrip().endswith((".", ":", "!", "?"))
            prev_short = prev_row is not None and prev_row["x1"] < 470
            if cur_item and cur_item["kind"] == "bullet":
                if cur_item["subs"] and not (same_p and dy > 24 and prev_period and r["x0"] < 150):
                    cur_item["subs"][-1].append(t)
                    prev_row, prev_pno = r, pno
                    continue
                if r["x0"] >= 150 and not (same_p and dy > 24 and prev_period):
                    cur_item["lineas"].append(t)
                    prev_row, prev_pno = r, pno
                    continue
                flush()

            is_new_para = (
                cur_item is None
                or (same_p and dy > 24 and (prev_period or prev_short))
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
        r"(?:las siguientes|siguientes medidas|siguientes líneas|siguientes acciones|siguientes objetivos|siguientes reformas|siguientes iniciativas|siguientes actuaciones|nos proponemos|proponemos|vamos a|para ello|en concreto|siguientes ejes|con este fin|compromisos para la próxima legislatura|en este sentido):\s*$|:\s*$",
        re.I,
    )

    def cat_de(b_id: int, sec_tit: str, sub_tit: str, txt: str) -> str:
        tl = f"{sec_tit}\n{sub_tit}\n{txt}".lower()
        base = BLOQUES_META[b_id - 1][4]
        if b_id == 1:
            if any(k in tl for k in ("inmigrant", "inmigración", "flujos migratorios", "extranjer", "permiso de residencia")):
                return "inmigracion"
        elif b_id == 2:
            if any(k in tl for k in ("sanidad", "salud", "hospital", "médic", "paciente", "farmacéut", "obesidad", "droga")):
                return "sanidad"
            if any(k in tl for k in ("consumo", "consumidor", "dependencia", "discapacidad", "pobreza", "exclusión", "pensión", "pensiones", "jubilac", "viudedad", "orfandad")):
                return "social"
            if any(k in tl for k in ("familia",)):
                return "familia"
        elif b_id == 3:
            if any(k in tl for k in ("vivienda", "alquiler", "rehabilitación", "urbanismo")):
                return "vivienda"
            if any(k in tl for k in ("mayores", "envejecimiento")):
                return "social"
            if any(k in tl for k in ("deporte",)):
                return "identidad"
        elif b_id == 4:
            if any(k in tl for k in ("financiación autonómica", "financiación local", "ayuntamiento", "comunidades autónomas")):
                return "territorio"
        elif b_id == 5:
            if any(k in tl for k in ("transporte", "ferrocarr", "carretera", "ave", "puerto", "aeropuerto", "alta velocidad")):
                return "infraestructuras"
            if any(k in tl for k in ("educación", "universidad", "beca", "escolar", "profesor", "formación profesional")):
                return "educacion"
        elif b_id == 6:
            if any(k in tl for k in ("agua", "cuenca", "hidrául", "regad", "trasvase", "desalaci")):
                return "infraestructuras"
            if any(k in tl for k in ("medio rural", "agricult", "ganad", "pesca", "biodiversidad", "forest", "montes")):
                return "rural"
        elif b_id == 7:
            if any(k in tl for k in ("mujer", "igualdad de género", "brecha salarial", "violencia de género")):
                return "social"
            if any(k in tl for k in ("seguridad", "terroris", "policía", "guardia civil", "delincuenc", "vial", "víctimas del terrorismo")):
                return "seguridad"
            if any(k in tl for k in ("cultura", "patrimonio", "lengua")):
                return "identidad"
            if any(k in tl for k in ("administración pública", "función pública", "funcionarios")):
                return "administracion"
            if any(k in tl for k in ("españa plural", "autonom", "ayuntamientos", "local", "estatut")):
                return "territorio"
            if any(k in tl for k in ("justicia", "juez", "judicial", "tribunal", "penal")):
                return "justicia"
        elif b_id == 8:
            if any(k in tl for k in ("defensa", "fuerzas armadas", "militar", "otan")):
                return "defensa"
            if any(k in tl for k in ("lengua", "cultura", "cervantes")):
                return "identidad"
        return base

    CIFRAS_PAT = [
        (r"0,7%\s+del\s+PIB|0,7%", "0,7 % del PIB", "ayuda al desarrollo", "compromiso en Ayuda Oficial al Desarrollo"),
        (r"3\.000\.000\s+de\s+nuevos\s+empleos|2\.000\.000", "millones de empleos", "empleo", "cifra de empleo citada en el programa"),
        (r"smi\s+de\s+800\s+euros|800\s+euros", "800 €/mes", "SMI", "objetivo de Salario Mínimo Interprofesional"),
        (r"300\.000\s+plazas", "300.000 plazas", "escuelas infantiles", "plazas de educación de 0 a 3 años"),
        (r"150\.000\s+viviendas", "150.000 viviendas/año", "vivienda protegida", "compromiso de vivienda protegida"),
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
            if tit_sec.isupper() and len(tit_sec) > 6:
                tit_sec = tit_sec.capitalize()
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
                (r"próxima legislatura|próximos cuatro años|cuatro años|durante la legislatura|en 2012", "Legislatura (4 años)"),
                (r"inmediata|inmediatamente|de forma inmediata|urgente", "Inmediata"),
                (r"progresivamente|paulatina|gradual|a medio plazo|horizonte 2020", "Progresivo / medio plazo"),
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
        "programa": "Motivos para creer",
        "subtitulo": "Programa electoral para las elecciones generales del 9 de marzo de 2008",
        "elecciones": "Elecciones generales · 9 de marzo de 2008",
        "pdf": "/programas/psoe-programa-9m-2008.pdf",
        "fuentePdf": FUENTE_PDF,
        "paginas": total_pags,
        "fechaPdf": fecha_pdf,
        "unidadMedida": "medida",
        "unidadMedidas": "medidas",
        "observaciones": [
            f"El texto se extrae directamente del PDF oficial del PSOE ({total_pags} páginas, texto seleccionable nativo).",
            f"Tras el Índice (págs. 3-6) y la Presentación de José Luis Rodríguez Zapatero (págs. 7-15), el programa se organiza en tres partes con 8 capítulos y {len(secciones)} epígrafes sin numeración correlativa global: aquí se extraen {len(medidas)} medidas y compromisos programáticos numerados del 1 al {len(medidas)}.",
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
        print("Uso: python scripts/extract_psoe_2008.py <pdf> <salida.json> [--depurar <volcado.txt>]")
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
