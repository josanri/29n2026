"""Extrae el programa de Izquierda Unida (Unidad Popular) para las generales del 20 de diciembre de 2015.

Estructura del PDF (340 páginas, Adobe InDesign CS6, TradeGothicNextLTPro 9,5 pt):
- Páginas 1-4: portada. Páginas 5-10: índice de los 10 cuadernos.
- Página 11: portada del Cuaderno 1. Página 13: introducción general («El país vive un momento de emergencia social…»).
- Cuadernos (bloques 1..10): Stag-Book 20 pt («CUADERNO 1: DEMOCRACIA» … «CUADERNO 10»).
- Secciones: Stag-Light 19 pt.
- Subapartados: TradeGothicNextLTPro-BdC 15 pt (14 pt en la p. 157).
- Propuestas: el documento no numera sus propuestas; cada viñeta de primer nivel («−», U+2212, en x < 55,
  con el texto sangrado a x ≈ 56,7) es una propuesta, numeradas correlativamente por su orden.
  Las subviñetas («•» o «−» en x ≥ 55) se integran dentro de la propuesta como párrafos «– …».

Uso: python scripts/extract_iu_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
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
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias  # noqa: E402

import fitz  # noqa: E402

PAGINAS = 340
PRIMERA_PAGINA = 11
TOTAL_MEDIDAS = 1173
FUENTE_PDF = "https://izquierdaunida.org/descargar-adjunto/KZnYWvxXZ_lgfezbanlNEg,,"

CIFRAS_PROGRAMA = [
    {"valor": "16 años", "unidad": "edad de voto", "texto": "reconocimiento del derecho al sufragio a partir de los 16 años", "contexto": "a partir de los 16 años", "medida": 2},
    {"valor": "30 años", "unidad": "inhabilitación", "texto": "inhabilitación máxima para condenados por delitos de corrupción", "contexto": "Ampliación hasta 30 años de la inhabilitación", "medida": 57},
    {"valor": "35 horas", "unidad": "semanales", "texto": "jornada laboral normal como medida de reparto del trabajo", "contexto": "jornada normal en 35 horas semanales", "medida": 164},
    {"valor": "1.176 €", "unidad": "al mes (14 pagas)", "texto": "salario mínimo (60 % del salario medio) en un máximo de 4 años", "contexto": "1176 euros al mes en 14 pagas", "medida": 173},
    {"valor": "45 días", "unidad": "por año", "texto": "indemnización por despido y recuperación de salarios de tramitación", "contexto": "indemnizaciones por despido hasta 45 días", "medida": 186},
    {"valor": "1.000.000", "unidad": "empleos", "texto": "creación directa en el primer año con el plan de Trabajo Garantizado", "contexto": "Creación directa de un millón de puestos de trabajo", "medida": 284},
    {"valor": "15.416 M€", "unidad": "primer año", "texto": "desembolso estimado para financiar los programas de Trabajo Garantizado", "contexto": "alcanza los 15.416 millones de euros", "medida": 287},
    {"valor": "65 años", "unidad": "jubilación", "texto": "edad normal de jubilación con plenos derechos (35 años cotizados)", "contexto": "jubilación con plenos derechos será de 65 años", "medida": 292},
    {"valor": "3 %", "unidad": "del PIB", "texto": "financiación pública mínima para las universidades públicas", "contexto": "destinando al menos el 3% del PIB", "medida": 533},
    {"valor": "6,7 %", "unidad": "del PIB", "texto": "financiación sanitaria pública mínima", "contexto": "alcanzar como mínimo el 6,7% del PIB", "medida": 575},
    {"valor": "7 %", "unidad": "del PIB", "texto": "aumento del gasto social para equipararlo a la media europea", "contexto": "hasta alcanzar el 7% del PIB", "medida": 666},
    {"valor": "690.000", "unidad": "niños y niñas", "texto": "reducción de la pobreza infantil (indicador AROPE) hasta 2020", "contexto": "en 690.000 niños y niñas hasta 2020", "medida": 733},
    {"valor": "70 %", "unidad": "electricidad renovable", "texto": "producción eléctrica con fuentes renovables en 2020", "contexto": "en 2020 el 70% de la electricidad se produzca con renovables", "medida": 892},
    {"valor": "100 %", "unidad": "energía renovable", "texto": "cobertura renovable y reducción del 50 % de la demanda para 2050", "contexto": "cubrir el 100% de la energía con fuentes renovables", "medida": 900},
    {"valor": "0,7 %", "unidad": "del PIB", "texto": "recursos destinados a políticas de cooperación internacional", "contexto": "Cesión del 0,7% del PIB a políticas de cooperación", "medida": 1173},
]

PLAZOS_PROGRAMA = [
    {"plazo": "Inmediata", "texto": "Derogación de la Ley 23/2013 del Factor de Sostenibilidad de las pensiones", "medida": 267},
    {"plazo": "Inmediata", "texto": "Igualación de la inversión pública educativa con la media europea", "medida": 434},
    {"plazo": "Inmediata", "texto": "Derogación de las reformas laborales del PP y del PSOE", "medida": 1053},
    {"plazo": "En el primer año", "texto": "Creación directa de un millón de puestos de trabajo en Trabajo Garantizado", "medida": 284},
    {"plazo": "En 4 años", "texto": "Salario mínimo al 60 % del salario medio (1.176 euros en 14 pagas)", "medida": 173},
    {"plazo": "Para 2020", "texto": "Reducir la pobreza infantil en 690.000 niños y niñas", "medida": 733},
    {"plazo": "Para 2020", "texto": "Producir el 70 % de la electricidad con fuentes renovables", "medida": 892},
    {"plazo": "Para 2050", "texto": "Reducir la demanda energética un 50 % y cubrir el 100 % con renovables", "medida": 900},
]

ORDEN_PLAZOS = ["Inmediata", "En el primer año", "En 4 años", "Para 2020", "Para 2050"]

DEROGA_MAP = {
    60: "Reforma de la Ley de Enjuiciamiento Criminal (plazos de instrucción)",
    118: "Ley de Libertad Religiosa de 1980",
    122: "Artículos 522 a 525 del Código Penal (ofensa a sentimientos religiosos)",
    219: "Normas de contratación pública que impiden reabsorber plantillas",
    229: "Artículos 315.3 y 558 del Código Penal (derecho de huelga)",
    267: "Ley 23/2013 del Factor de Sostenibilidad de las pensiones",
    318: "Real Decreto-ley 20/2012 sobre el IVA",
    758: "Ley Orgánica 1/2014 de modificación de la LOPJ (justicia universal)",
    761: "Ley de Seguridad Ciudadana 4/2015",
    823: "Ley de Propiedad Intelectual",
    1013: "Real Decreto-ley 16/2012 (exclusión sanitaria)",
    1053: "Reformas laborales del PP y del PSOE",
    1134: "Ley de Extranjería",
}

CUADERNOS_META = {
    1: ("Democracia: por un gobierno del pueblo", "CUADERNO 1: DEMOCRACIA", "Por un gobierno del pueblo", "democracia"),
    2: ("Democracia: gobernar obedeciendo", "CUADERNO 2: DEMOCRACIA", "Gobernar obedeciendo", "democracia"),
    3: ("Economía: las personas y el empleo", "CUADERNO 3: ECONOMÍA", "Las personas y el empleo en el centro de la economía", "empleo"),
    4: ("Economía: recaudación y modelo productivo", "CUADERNO 4: ECONOMÍA", "Otra forma de recaudar. Repartir la riqueza. Hacia otro modelo productivo", "fiscalidad"),
    5: ("Educación: otra educación es posible", "CUADERNO 5: EDUCACIÓN", "Otra educación es posible", "educacion"),
    6: ("Salud y bienestar social", "CUADERNO 6: SALUD Y BIENESTAR SOCIAL", "Por un sistema sanitario público, universal y de calidad. Políticas de bienestar social", "sanidad"),
    7: ("Servicios públicos", "CUADERNO 7: SERVICIOS PÚBLICOS", "Justicia, vivienda, cultura y comunicación", "justicia"),
    8: ("Medioambiente", "CUADERNO 8: MEDIOAMBIENTE", "Propuestas ambientales para un país sostenible", "energia"),
    9: ("Feminismo y LGTBI", "CUADERNO 9: FEMINISMO Y LGTBI", "Feminismo imprescindible y LGTBI: por la conquista de la igualdad real", "democracia"),
    10: ("Emigración, refugio, paz y solidaridad", "CUADERNO 10: EMIGRACIÓN, REFUGIO, PAZ Y SOLIDARIDAD", "Emigración y refugio. Paz y solidaridad", "exterior"),
}

LIGADURAS = {
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\u00a0": " ",
    "\u2018": "‘",
    "\u2019": "’",
    "’’": "»",
    "‘‘": "«",
}

GUIONES_COMPUESTOS = (
    "anti-", "auto-", "co-", "ex-", "inter-", "macro-", "micro-", "multi-", "neo-",
    "no-", "pos-", "post-", "pre-", "pro-", "re-", "semi-", "socio-", "sub-", "super-",
    "tele-", "trans-", "vice-", "público-", "publico-", "político-", "politico-",
    "económico-", "economico-", "jurídico-", "juridico-", "técnico-", "tecnico-",
    "hispano-", "euro-", "agro-", "eco-", "bio-", "ciber-", "lgbt-", "lgtb-",
    "2010-", "2014-", "2015-", "2016-", "2017-", "2018-", "2019-", "2020-",
)


def limpiar_texto(texto: str) -> str:
    for k, v in LIGADURAS.items():
        texto = texto.replace(k, v)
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
            if any(ult.startswith(p) for p in GUIONES_COMPUESTOS) or (ln and ln[0].isupper()):
                out = out + ln
            else:
                out = out[:-1] + ln
        else:
            out = out + " " + ln
    return out.strip()


def titulo_desde_texto(texto: str, max_len: int = 115) -> str:
    primera = texto.split("\n\n")[0].strip()
    # Cortar en primer punto o dos puntos que no sea abreviatura (art., núm., etc.)
    for m in re.finditer(r"(?:\.(?:\s|$)|:(?:\s|$))", primera):
        pos = m.start()
        if pos < 12 or pos > 135:
            continue
        pref = primera[:pos]
        if re.search(r"\b(?:art|arts|núm|num|pág|pag|etc|dr|sr|sra|ej|p\.ej|ee\.uu|r\.d|d\.l)$", pref, re.I):
            continue
        return pref.strip().rstrip(".,;:")
    if len(primera) <= max_len:
        return primera.rstrip(".,;:")
    corte = primera[:max_len].rsplit(" ", 1)[0].rstrip(".,;:")
    return corte + "…"


def leer_filas(doc: fitz.Document) -> list[dict]:
    filas = []
    for pno in range(PRIMERA_PAGINA, len(doc) + 1):
        page = doc[pno - 1]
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
                # Pie de página
                if sz <= 8.5:
                    continue
                # Cabecera blanca repetida (no portada)
                if col == 0xFFFFFF and sz < 18.0:
                    continue
                # Portada blanca: solo nos interesa el bloque, no el texto repetido
                if col == 0xFFFFFF:
                    continue
                txt = "".join(s["text"] for s in l["spans"])
                txt_clean = limpiar_texto(txt)
                if not txt_clean:
                    continue
                # Descartar rótulos de portada y ladillos marginales en BdC 12 pt
                if fn == "TradeGothicNextLTPro-BdC" and sz == 12.0:
                    continue
                raw.append({
                    "pagina": pno,
                    "x": round(l["bbox"][0], 1),
                    "x1": round(l["bbox"][2], 1),
                    "y": round(l["bbox"][1], 1),
                    "tam": sz,
                    "fuente": fn,
                    "texto": txt_clean,
                })
        # Ordenar por y, luego x, y unir piezas en la misma y (tolerancia 2.5 pt)
        raw.sort(key=lambda r: (round(r["y"] / 2.5), r["x"]))
        merged = []
        for r in raw:
            if merged and abs(r["y"] - merged[-1]["y"]) <= 2.5 and r["pagina"] == merged[-1]["pagina"]:
                prev = merged[-1]
                # Si la pieza anterior era solo marca de viñeta '−' o '•'
                if prev["texto"] in ("−", "− −", "•", "-", "–") and r["texto"] in ("−", "•", "-", "–"):
                    prev["x"] = min(prev["x"], r["x"])
                    continue
                if prev["texto"] in ("−", "•", "-", "–"):
                    prev["marca"] = prev["texto"]
                    prev["marca_x"] = prev["x"]
                    prev["texto"] = r["texto"]
                    prev["fuente"] = r["fuente"]
                    prev["tam"] = r["tam"]
                    prev["x_texto"] = r["x"]
                    prev["x1"] = max(prev["x1"], r["x1"])
                    continue
                gap = r["x"] - prev["x1"]
                sep = " " if gap > 1.5 else ""
                prev["texto"] = (prev["texto"] + sep + r["texto"]).strip()
                prev["x1"] = max(prev["x1"], r["x1"])
            else:
                item = dict(r)
                item["marca"] = None
                item["marca_x"] = None
                item["x_texto"] = r["x"]
                # Detectar viñeta pegada al inicio de la línea
                m_bul = re.match(r"^([−•–])\s+(.*)$", item["texto"])
                if m_bul:
                    item["marca"] = m_bul.group(1)
                    item["marca_x"] = item["x"]
                    item["texto"] = m_bul.group(2).strip()
                merged.append(item)
        # Eliminar filas que quedaron siendo solo una marca suelta
        for m in merged:
            if m["texto"] in ("−", "•", "-", "–"):
                continue
            filas.append(m)
    return filas


def categoria_para(bloque: int, sec_titulo: str, sub_titulo: str, texto: str) -> str:
    sec = sec_titulo.lower()
    sub = (sub_titulo or "").lower()
    txt = texto.lower()

    if bloque == 1:
        if "federal" in sec or "federal" in sub:
            return "territorio"
        return "democracia"

    if bloque == 2:
        if "memoria" in sec:
            return "identidad"
        if "laicismo" in sec:
            if "fiscal" in sub or "económic" in sub:
                return "fiscalidad"
            return "democracia"
        if "transparencia" in sec:
            return "democracia"
        if "fraude fiscal" in sub:
            return "fiscalidad"
        if "contratación" in sub:
            return "administracion"
        if "persecución" in sub or "delitos" in sub or "corrupción" in sec and ("penal" in txt or "fiscalía" in txt or "juez" in txt or "delito" in txt):
            return "justicia"
        return "democracia"

    if bloque == 3:
        if "pension" in sec or "pension" in sub or "seguridad social" in sub or "renta" in sec:
            return "social"
        return "empleo"

    if bloque == 4:
        if "ttip" in sub or "tratado comercial" in sub:
            return "exterior"
        if "135" in sub or "reforma local" in sub or "deuda pública" in sub or "contrataciones públicas" in sub:
            return "administracion"
        if "energ" in sub:
            return "energia"
        if "agraria" in sub or "alimentaria" in sub or "rural" in sub:
            return "rural"
        if "comunicaciones" in sub:
            return "infraestructuras"
        if "formación profesional" in sub:
            return "educacion"
        if "cultura" in sub:
            return "identidad"
        if any(k in sub for k in ("i+d", "ciencia", "modelo productivo", "economía social", "pyme", "autónomo", "turismo", "comercio", "minería", "polo público")):
            return "innovacion"
        return "fiscalidad"

    if bloque == 5:
        if "investigación" in sec or "investigación científica" in sub:
            return "innovacion"
        return "educacion"

    if bloque == 6:
        if "infancia" in sub:
            return "familia"
        if "bienestar" in sec or "servicios sociales" in sub or "dependencia" in sub or "discapacidad" in sub:
            return "social"
        return "sanidad"

    if bloque == 7:
        if "vivienda" in sec:
            return "vivienda"
        if "cultura" in sec:
            return "identidad"
        if "comunicación" in sec:
            return "democracia"
        if "libertad de reunión" in sub:
            return "democracia"
        return "justicia"

    if bloque == 8:
        if "transporte" in sec or "agua" in sec:
            return "infraestructuras"
        if "agricultura" in sec or "pesca" in sec:
            return "rural"
        if "protección animal" in sec:
            if "espectáculos" in sub or "tauromaquia" in txt or "taurin" in txt:
                return "identidad"
            if "maltrato" in sub or "código penal" in txt:
                return "justicia"
            return "rural"
        return "energia"

    if bloque == 9:
        if "violencia de género" in sub:
            return "seguridad"
        if "salud" in sub:
            return "sanidad"
        if "empleo" in sub or "laboral" in sub:
            return "empleo"
        if "educa" in sub or "universidad" in sub or "currículo" in sub or "acoso escolar" in sub or "menores transexuales" in sub:
            return "educacion"
        if "fronteras" in sub:
            return "exterior"
        return "democracia"

    if bloque == 10:
        if "emigración" in sec or "emigración" in sub or "refugiad" in sub:
            if "educación" in sub:
                return "educacion"
            return "inmigracion"
        if "otan" in sub or "desarme" in sub or "militar" in sub:
            return "defensa"
        return "exterior"

    return CUADERNOS_META[bloque][3]


def construir(pdf_path: str) -> dict:
    doc = fitz.open(pdf_path)
    assert len(doc) == PAGINAS, f"Esperadas {PAGINAS} páginas, hay {len(doc)}"
    filas = leer_filas(doc)

    # Extraer presentación (página 13)
    pres_lineas = []
    pres_p = []
    last_y = None
    for f in filas:
        if f["pagina"] == 13:
            if last_y is not None and f["y"] - last_y > 16:
                pres_p.append(unir_lineas(pres_lineas))
                pres_lineas = []
            pres_lineas.append(f["texto"])
            last_y = f["y"]
    if pres_lineas:
        pres_p.append(unir_lineas(pres_lineas))
    presentacion_texto = "\n\n".join(pres_p)

    # Recorrer filas para construir bloques, secciones, subapartados y propuestas
    bloques_map = {}
    secciones = []
    medidas = []

    cur_bloque = None
    cur_sec = None
    cur_sub_idx = None
    cur_sub_tit = None
    cur_prop = None  # {"pagina": int, "parrafos": [list[str]], "last_y": float, "last_p": int}
    sec_counters = Counter()

    def cerrar_propuesta():
        nonlocal cur_prop
        if not cur_prop:
            return
        parrs = [unir_lineas(p) for p in cur_prop["parrafos"]]
        parrs = [p for p in parrs if p]
        texto = "\n\n".join(parrs)
        if texto:
            n = len(medidas) + 1
            cat = categoria_para(cur_bloque, cur_sec["titulo"], cur_sub_tit, texto)
            tit = titulo_desde_texto(texto)
            medidas.append({
                "n": n,
                "bloque": cur_bloque,
                "seccion": cur_sec["id"],
                "subapartado": cur_sub_idx,
                "pagina": cur_prop["pagina"],
                "titulo": tit,
                "tituloFrase": tit,
                "texto": texto,
                "oculta": False,
                "categoria": cat,
                "colectivos": coincidencias(texto, COLECTIVOS),
                "palancas": coincidencias(texto, PALANCAS),
                "territorios": coincidencias(texto, TERRITORIOS),
                "cifras": [],
                "plazo": None,
                "deroga": None,
            })
        cur_prop = None

    i = 0
    while i < len(filas):
        f = filas[i]
        # Saltar página 13 (ya usada en presentación)
        if f["pagina"] == 13:
            i += 1
            continue

        # 1. Cuaderno (Stag-Book 20 pt)
        if f["fuente"] == "Stag-Book" and f["tam"] == 20.0:
            cerrar_propuesta()
            m = re.match(r"^CUADERNO\s+(\d+)", f["texto"], re.I)
            if m:
                cid = int(m.group(1))
                cur_bloque = cid
                cur_sec = None
                cur_sub_idx = None
                cur_sub_tit = None
                if cid not in bloques_map:
                    tit, mayus, lema, _ = CUADERNOS_META[cid]
                    bloques_map[cid] = {
                        "id": cid,
                        "titulo": tit,
                        "tituloMayus": mayus,
                        "lema": lema,
                        "cita": "",
                        "intro": "",
                        "pagina": f["pagina"],
                    }
            i += 1
            continue

        if cur_bloque is None:
            i += 1
            continue

        # 2. Sección (Stag-Light 19 pt) - puede ocupar varias líneas consecutivas
        if f["fuente"] == "Stag-Light" and f["tam"] == 19.0:
            cerrar_propuesta()
            partes = [f["texto"]]
            p_ini = f["pagina"]
            j = i + 1
            while j < len(filas) and filas[j]["fuente"] == "Stag-Light" and filas[j]["tam"] == 19.0 and filas[j]["pagina"] == p_ini and filas[j]["y"] - filas[j - 1]["y"] < 28:
                partes.append(filas[j]["texto"])
                j += 1
            tit_sec = unir_lineas(partes)
            # "INTRODUCCIÓN" en Cuaderno 5 es introducción del bloque, no sección de propuestas
            if tit_sec.upper() == "INTRODUCCIÓN":
                cur_sec = None
                cur_sub_idx = None
                cur_sub_tit = None
                i = j
                continue
            sec_counters[cur_bloque] += 1
            sid = f"{cur_bloque}.{sec_counters[cur_bloque]}"
            cur_sec = {
                "id": sid,
                "bloque": cur_bloque,
                "titulo": tit_sec,
                "tituloFrase": tit_sec,
                "intro": "",
                "pagina": p_ini,
                "subapartados": [],
            }
            secciones.append(cur_sec)
            cur_sub_idx = None
            cur_sub_tit = None
            i = j
            continue

        # 3. Subapartado (BdC 14/15 pt) - puede ocupar varias líneas consecutivas
        if f["fuente"] == "TradeGothicNextLTPro-BdC" and f["tam"] in (14.0, 15.0):
            cerrar_propuesta()
            partes = [f["texto"]]
            p_ini = f["pagina"]
            j = i + 1
            while j < len(filas) and filas[j]["fuente"] == "TradeGothicNextLTPro-BdC" and filas[j]["tam"] in (14.0, 15.0) and filas[j]["pagina"] == p_ini and filas[j]["y"] - filas[j - 1]["y"] < 24:
                partes.append(filas[j]["texto"])
                j += 1
            tit_sub = unir_lineas(partes).rstrip(":")
            # Si todavía no hay sección en este bloque (p.ej. antes de primera Stag-Light), crear una
            if cur_sec is None:
                sec_counters[cur_bloque] += 1
                sid = f"{cur_bloque}.{sec_counters[cur_bloque]}"
                cur_sec = {
                    "id": sid,
                    "bloque": cur_bloque,
                    "titulo": CUADERNOS_META[cur_bloque][2],
                    "tituloFrase": CUADERNOS_META[cur_bloque][2],
                    "intro": "",
                    "pagina": p_ini,
                    "subapartados": [],
                }
                secciones.append(cur_sec)
            # Normalizar mayúsculas a frase si todo está en mayúsculas
            if tit_sub.isupper():
                tit_sub = tit_sub[0] + tit_sub[1:].lower()
                # Restaurar siglas frecuentes
                for sigla in ("IRPF", "IVA", "PIB", "UE", "EE.UU", "TTIP", "FROB", "I+D+i", "PYME", "LGTBI", "LGBTIFÓBICO", "OTAN", "SFS", "PAC"):
                    tit_sub = re.sub(rf"\b{re.escape(sigla.lower())}\b", sigla, tit_sub)
            cur_sub_tit = tit_sub
            existente = next((idx for idx, s in enumerate(cur_sec["subapartados"]) if s["titulo"] == tit_sub), None)
            if existente is None:
                cur_sub_idx = len(cur_sec["subapartados"])
                cur_sec["subapartados"].append({"titulo": tit_sub, "intro": ""})
            else:
                cur_sub_idx = existente
            i = j
            continue

        # 4. Viñeta de primer nivel (marca en x < 55)
        if f["marca"] in ("−", "-", "–") and f["marca_x"] is not None and f["marca_x"] < 55:
            cerrar_propuesta()
            if cur_sec is None:
                sec_counters[cur_bloque] += 1
                sid = f"{cur_bloque}.{sec_counters[cur_bloque]}"
                cur_sec = {
                    "id": sid,
                    "bloque": cur_bloque,
                    "titulo": CUADERNOS_META[cur_bloque][2],
                    "tituloFrase": CUADERNOS_META[cur_bloque][2],
                    "intro": "",
                    "pagina": f["pagina"],
                    "subapartados": [],
                }
                secciones.append(cur_sec)
            cur_prop = {
                "pagina": f["pagina"],
                "parrafos": [[f["texto"]]],
                "last_y": f["y"],
                "last_p": f["pagina"],
            }
            i += 1
            continue

        # 5. Subviñeta dentro de una propuesta abierta (• o − en x >= 55)
        if cur_prop is not None and f["marca"] in ("•", "−", "-", "–") and f["marca_x"] is not None and f["marca_x"] >= 55:
            cur_prop["parrafos"].append(["– " + f["texto"]])
            cur_prop["last_y"] = f["y"]
            cur_prop["last_p"] = f["pagina"]
            i += 1
            continue

        # 6. Continuación de propuesta abierta (sangrada a x >= 50)
        if cur_prop is not None and f["x_texto"] >= 50:
            dy = f["y"] - cur_prop["last_y"] if f["pagina"] == cur_prop["last_p"] else 0
            if dy > 16:
                cur_prop["parrafos"].append([f["texto"]])
            else:
                cur_prop["parrafos"][-1].append(f["texto"])
            cur_prop["last_y"] = f["y"]
            cur_prop["last_p"] = f["pagina"]
            i += 1
            continue

        # 7. Línea no sangrada (x < 50): cierra cualquier propuesta abierta (es prosa de diagnóstico/intro o rótulo)
        if cur_prop is not None:
            cerrar_propuesta()
        i += 1

    cerrar_propuesta()

    bloques = [bloques_map[k] for k in sorted(bloques_map)]
    # Eliminar secciones sin ninguna medida (p.ej. si hubiera una solo introductoria)
    secs_con_medidas = {m["seccion"] for m in medidas}
    secciones = [s for s in secciones if s["id"] in secs_con_medidas]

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
        "programa": "Cuadernos programáticos para la Unidad Popular",
        "subtitulo": "Programa para las elecciones generales del 20 de diciembre de 2015",
        "elecciones": "Elecciones generales · 20 de diciembre de 2015",
        "pdf": "/programas/iu-cuadernos-unidad-popular-2015.pdf",
        "fuentePdf": FUENTE_PDF,
        "paginas": PAGINAS,
        "fechaPdf": "2015-12-01",
        "unidadMedida": "propuesta",
        "unidadMedidas": "propuestas",
        "observaciones": [
            f"El programa oficial se organiza en 10 cuadernos temáticos sin numerar sus propuestas: aquí cada viñeta de primer nivel («−») es una propuesta, numeradas del 1 al {len(medidas)} por su orden, con sus subviñetas dentro y su primera frase como título.",
            "La fecha del documento (2015-12-01) corresponde a la fecha de modificación de los metadatos del PDF oficial.",
            "La taxonomía común no tiene categoría de protección animal: esas propuestas del Cuaderno 8 van a la categoría más cercana (maltrato y Código Penal a Justicia; tauromaquia y espectáculos a Lengua, cultura y memoria; ganadería, caza y fauna a Campo, mar y mundo rural)."
        ],
        "presentacion": {
            "titulo": "Por un gobierno del pueblo",
            "texto": presentacion_texto,
        },
        "cifras": CIFRAS_PROGRAMA,
        "plazos": PLAZOS_PROGRAMA,
        "ordenPlazos": ORDEN_PLAZOS,
        "verbos": [],
        "bloques": bloques,
        "secciones": secciones,
        "medidas": medidas,
    }


def main():
    if len(sys.argv) < 3:
        print("Uso: python scripts/extract_iu_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]")
        sys.exit(1)
    pdf_path = sys.argv[1]
    out_path = sys.argv[2]
    depurar = None
    if "--depurar" in sys.argv:
        idx = sys.argv.index("--depurar")
        depurar = sys.argv[idx + 1]

    data = construir(pdf_path)
    Path(out_path).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {out_path}: {len(data['bloques'])} bloques, {len(data['secciones'])} secciones, {len(data['medidas'])} propuestas")

    if depurar:
        lines = []
        for m in data["medidas"]:
            lines.append(f"#{m['n']} [B{m['bloque']} S{m['seccion']} p.{m['pagina']} cat={m['categoria']}] ({m['subapartado'] or '-'})")
            lines.append(f"  TIT: {m['titulo']}")
            lines.append(f"  TXT: {m['texto']}")
            lines.append("")
        Path(depurar).write_text("\n".join(lines), encoding="utf-8")
        print(f"Volcado en {depurar}")


if __name__ == "__main__":
    main()
