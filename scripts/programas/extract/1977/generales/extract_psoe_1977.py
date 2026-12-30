"""Extrae el programa del PSOE para las elecciones generales del 15 de junio de 1977.

El PDF oficial (30 páginas) es un escaneo sin capa de texto, leído mediante el motor OCR de
Windows (es-ES) sobre imágenes a 300 dpi (`.cache/1977/psoe-ocr/d300/`):
- Página 1: portada («PSOE 77»).
- Páginas 2-3 (numeración impresa 1-2): «INTRODUCCION».
- Páginas 4-8 (3-7): Bloque I, «La democracia, lo primero» (Por una Constitución democrática,
  Convivir en libertad —incluye los 19 puntos del Estatuto de Libertades— y Garantizar las
  libertades colectivas).
- Páginas 9-24 (8-23): Bloque II, «Cambiar la vida» (Administración honesta, crisis económica,
  pleno empleo, Seguridad Social, reforma fiscal, reforma agraria, vivienda, enseñanza, cultura,
  calidad de vida, mujer, tercera edad, juventud y Ejército).
- Páginas 25-27 (24-26): Bloque III, «Abrir España al mundo» (política exterior y Europa).
- Páginas 28-30: lema de cierre («Votar PSOE es…») y contraportada («Socialismo es libertad»).

Uso: python scripts/extract_psoe_1977.py <pdf> <salida.json> [--render] [--depurar <volcado.txt>]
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
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias  # noqa: E402

import fitz  # noqa: E402

ROOT = Path(__file__).resolve().parents[5]
OCR_DIR = ROOT / ".cache" / "1977" / "psoe-ocr" / "d300"
PAGINAS = 30
TOTAL_MEDIDAS = 77
FUENTE_PDF = "https://www.psoe.es/transparencia/informacion-politica-organizativa/programa/"

GUIONES_COMPUESTOS = (
    "socio-", "técnico-",
)

# Correcciones puntuales de OCR verificadas contra las imágenes de página.
OCR_FIXES = [
    (r"\bEI\b", "El"),
    (r"\beI\b", "el"),
    (r"\bFn\b", "En"),
    (r"\bcs\b", "es"),
    (r"\bdc\b", "de"),
    (r"\bcn\b", "en"),
    (r"\bcl\b", "el"),
    (r"\bquc\b", "que"),
    (r"\bantc\b", "ante"),
    (r"\bcorno\b", "como"),
    (r"\bmcdiante\b", "mediante"),
    (r"\bpcrsonas\b", "personas"),
    (r"\bprc-?\s*sencia\b", "presencia"),
    (r"\bdeficientc\b", "deficiente"),
    (r"\bdebcn\b", "deben"),
    (r"\baprucbc\b", "apruebe"),
    (r"\bseric\b", "serie"),
    (r"\bimponc\b", "impone"),
    (r"coopera\s*[•\-]?\s*ción", "cooperación"),
    (r"\bconsecuencla\b", "consecuencia"),
    (r"\bclección\b", "elección"),
    (r"\bclcccioncs\b", "elecciones"),
    (r"\bmaniftsstación\b", "manifestación"),
    (r"\bprofaional\b", "profesional"),
    (r"\bITIás\b", "más"),
    (r"\(\)bjetivo\b", "objetivo"),
    (r"\bcoc\)perativista\b", "cooperativista"),
    (r"\bsocioeconómi-\s*coa\b", "socioeconómico."),
    (r"\btrabajos derecho\b", "trabajo, derecho"),
    (r"\bNos en estos momentos\b", "Nos encontramos en estos momentos"),
    (r"\bde acuerdo con las causas quc\b", "de acuerdo con las causas que"),
    (r"\bcondiclones\b", "condiciones"),
    (r"\bSoCial\b", "Social"),
    (r"\bunos Intereses\b", "unos intereses"),
    (r"\bhonestidad c integridad\b", "honestidad e integridad"),
    (r"ciudadanos\*", "ciudadanos."),
    (r"anterior\*", "anterior."),
    (r"\bticne\b", "tiene"),
    (r"que' ser", "que ser"),
    (r"trabajadores, Sin", "trabajadores. Sin"),
    (r"crisis económica, Los", "crisis económica. Los"),
    (r"características humanas, Las", "características humanas. Las"),
    (r"\bcivii,", "civil."),
    (r"\bdel dclito\b", "del delito"),
    (r"\bdcl delito\b", "del delito"),
    (r"coopera-\s*•?\s*ción", "cooperación"),
    (r"\bEn conse-\s*cuencla", "En consecuencia"),
    (r"\b10 (?=(?:decisivo|contrario|referente|cual)\b)", "lo "),
    (r"\bdel trabajos\b", "del trabajo,"),
    (r"\bcl 1\b", "el 1"),
    (r"\bcl 53\b", "el 53"),
    (r"\bcl régimen\b", "el régimen"),
    (r"\bEI\s+establecimiento\b", "El establecimiento"),
    (r"\bal trabajos\b", "al trabajo,"),
    (r"estatalizada-—", "estatalizada—"),
    (r"pueblo,\s*$", "pueblo."),
    (r"cual,\s*$", "cual."),
    (r"sociales,\s*$", "sociales."),
    (r"sociedad,\s*$", "sociedad."),
    (r"económicos,\s*$", "económicos."),
    (r"Que-?\s*$", "Que"),
    (r"\s*\*\s*$", "."),
    (r"^•\s*", ""),
    (r"^e\s+(?=Crear la figura)", ""),
    (r"^—\s*", ""),
    (r"\s+([,.;:])", r"\1"),
    (r" {2,}", " "),
]

BLOQUE_CATEGORIA_BASE = {
    1: "democracia",
    2: "empleo",
    3: "exterior",
}

CATEGORIA_MEDIDA: dict[int, str] = {
    5: "justicia",
    6: "sanidad",
    7: "seguridad",
    8: "seguridad",
    11: "defensa",
    12: "justicia",
    13: "justicia",
    14: "familia",
    15: "social",
    18: "administracion",
    19: "empleo",
    20: "educacion",
    **{n: "territorio" for n in range(21, 26)},
    26: "administracion",
    27: "fiscalidad",
    29: "social",
    30: "administracion",
    32: "social",
    37: "sanidad",
    38: "social",
    39: "fiscalidad",
    40: "fiscalidad",
    41: "fiscalidad",
    **{n: "rural" for n in range(42, 50)},
    **{n: "vivienda" for n in range(50, 54)},
    **{n: "educacion" for n in range(54, 58)},
    58: "identidad",
    59: "identidad",
    60: "identidad",
    61: "energia",
    62: "empleo",
    63: "social",
    64: "social",
    65: "fiscalidad",
    66: "social",
    67: "social",
    68: "educacion",
    69: "defensa",
    70: "defensa",
    71: "defensa",
}

CIFRAS_PROGRAMA: list[dict] = [
    {"valor": "5 %", "unidad": "aumento de plantilla", "texto": "umbral anual para obtener disminución progresiva del impuesto sobre la renta", "contexto": "en más de un 5 por 100", "medida": 28},
    {"valor": "40 horas", "unidad": "semanales", "texto": "reducción de la jornada laboral", "contexto": "cuarenta horas semanales", "medida": 31},
    {"valor": "60 años", "unidad": "jubilación", "texto": "reducción de la edad de jubilación", "contexto": "a los sesenta años", "medida": 32},
    {"valor": "800 pts", "unidad": "diarias", "texto": "salario mínimo diario para asegurar retribuciones dignas", "contexto": "salario mínimo de 800 pesetas diarias", "medida": 36},
    {"valor": "800 pts", "unidad": "diarias (pensión)", "texto": "pensión mínima nunca inferior al salario mínimo obligatorio", "contexto": "800 pesetas diarias", "medida": 63},
    {"valor": "18 años", "unidad": "mayoría de edad", "texto": "mayoría de edad y enseñanza gratuita obligatoria hasta esa edad", "contexto": "a los dieciocho años", "medida": 68},
]

PLAZOS_PROGRAMA: list[dict] = [
    {"plazo": "Inmediata", "texto": "Conseguir una nueva Constitución democrática que asegure las libertades", "medida": 1},
    {"plazo": "Inmediata", "texto": "Medidas concretas para superar la crisis económica y repartir su coste social", "medida": 27},
    {"plazo": "Primer Gobierno democrático", "texto": "Solicitar el ingreso en el Consejo de Europa y la adhesión a la Convención Europea de Derechos Humanos", "medida": 72},
]

ORDEN_PLAZOS: list[str] = ["Inmediata", "Primer Gobierno democrático"]
DEROGA_MAP: dict[int, str] = {}


def render_y_ocr(pdf_path: str):
    OCR_DIR.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf_path)
    mat = fitz.Matrix(300 / 72, 300 / 72)
    for i, page in enumerate(doc, 1):
        pix = page.get_pixmap(matrix=mat, colorspace=fitz.csGRAY)
        pix.save(OCR_DIR / f"p{i:02d}.png")
    subprocess.run(
        ["powershell", "-File", str(ROOT / "scripts" / "ocr_pages.ps1"), str(OCR_DIR)],
        check=True,
    )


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


def cargar_paginas_ocr() -> dict[int, list[dict]]:
    paginas: dict[int, list[dict]] = {}
    for pno in range(1, PAGINAS + 1):
        jf = OCR_DIR / f"p{pno:02d}.json"
        if not jf.exists():
            raise FileNotFoundError(f"Falta {jf}. Ejecuta con --render primero.")
        raw = json.loads(jf.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            raw = [raw]
        raw.sort(key=lambda r: (r["y0"], r["x0"]))
        # Quitar el número de página impreso al pie (y0 > 2180 y texto numérico corto)
        lines = []
        for r in raw:
            t = r["t"].strip()
            if r["y0"] > 2180 and re.fullmatch(r"\d{1,2}", t):
                continue
            # Quitar ruido lateral ("•" suelto de artefacto de escáner si es un solo carácter en borde)
            if t in ("|", "—", "•") and (r["x1"] - r["x0"]) < 30:
                continue
            lines.append(r)
        paginas[pno] = lines
    return paginas


def extraer_parrafos_paginas(paginas: dict[int, list[dict]], p_ini: int, p_fin: int) -> list[dict]:
    """Agrupa las líneas OCR de un rango de páginas en párrafos y cabeceras."""
    items: list[dict] = []
    cur: dict | None = None

    def flush():
        nonlocal cur
        if cur is not None:
            cur["texto"] = unir_lineas(cur["lineas"])
            items.append(cur)
            cur = None

    for pno in range(p_ini, p_fin + 1):
        lines = paginas[pno]
        for idx, r in enumerate(lines):
            t = r["t"].strip()
            x0, y0 = r["x0"], r["y0"]
            # Cabecera en mayúsculas
            letras = re.sub(r"[^A-Za-zÁÉÍÓÚÑÜ]", "", t)
            es_mayus = bool(letras) and letras.isupper() and len(letras) >= 6
            # En p10 y p14 hay frases en mayúsculas dentro de un párrafo ("LA DEMOCRACIA LA TIENEN", "CONSOLIDACION DE LA DEMOCRACIA.")
            en_cuerpo = (pno == 10 and y0 > 1300) or (pno == 14 and y0 < 1500) or (pno == 13 and 700 <= y0 <= 1280) or (pno == 16 and 700 <= y0 <= 1100) or (pno == 5 and 550 <= y0 <= 700)
            if es_mayus and not en_cuerpo:
                # Si continúa una cabecera previa en la misma página
                if cur and cur["tipo"] == "heading" and cur["pagina"] == pno and (y0 - cur["last_y"]) < 110:
                    cur["lineas"].append(t)
                    cur["last_y"] = y0
                else:
                    flush()
                    cur = {"tipo": "heading", "pagina": pno, "lineas": [t], "last_y": y0, "last_p": pno, "last_texto": t, "body_x0": x0}
                continue

            # Detectar inicio de nuevo párrafo por sangría, separación vertical o marca de viñeta
            dy_cur = (y0 - cur["last_y"]) if (cur is not None and pno == cur["last_p"]) else 999
            es_vinieta = (t.startswith(("•", "— ")) or (pno == 17 and t.startswith("e "))) and not (pno == 27 and t.startswith("•ción"))
            # En p.6 cada punto del Estatuto de Libertades empieza en x >= 350 tras una línea acabada en '.' o ':'
            if pno == 6 and x0 >= 350 and cur is not None and cur["last_texto"].rstrip().endswith((".", ":")):
                es_vinieta = True
            # En p.15, p.16, p.18, p.19, p.22, p.23 las viñetas sangradas tienen separación vertical (dy > 82)
            # y solo abren viñeta nueva tras salto de página si el párrafo anterior terminó en punto o dos puntos
            acabado_cur = cur is not None and cur["last_texto"].rstrip().endswith((".", ":", "*"))
            if pno in (15, 16, 18, 19, 22, 23) and x0 >= 250 and cur is not None and (dy_cur > 82 if pno == cur["last_p"] else acabado_cur):
                if (
                    pno == 15
                    or (pno == 16 and y0 > 1350)
                    or (pno == 18 and y0 > 1050)
                    or (pno == 19 and (y0 < 500 or y0 > 1700))
                    or (pno == 22 and y0 > 2050)
                    or (pno == 23 and y0 < 1100)
                ):
                    es_vinieta = True

            if cur is None or cur["tipo"] == "heading":
                flush()
                cur = {"tipo": "bullet" if es_vinieta else "para", "pagina": pno, "lineas": [t], "last_y": y0, "last_p": pno, "last_texto": t, "body_x0": x0}
            else:
                mismo_p = pno == cur["last_p"]
                dy = (y0 - cur["last_y"]) if mismo_p else 0
                es_sangrado = (x0 - cur["body_x0"]) >= 60 and dy > 82
                if es_vinieta:
                    flush()
                    cur = {"tipo": "bullet", "pagina": pno, "lineas": [t], "last_y": y0, "last_p": pno, "last_texto": t, "body_x0": x0}
                elif mismo_p and dy > 82 and (cur["last_texto"].rstrip().endswith((".", ":", "*")) or dy > 102 or es_sangrado):
                    flush()
                    cur = {"tipo": "para", "pagina": pno, "lineas": [t], "last_y": y0, "last_p": pno, "last_texto": t, "body_x0": x0}
                elif not mismo_p:
                    # En cambio de página, si la línea anterior acabó en punto o dos puntos
                    acabado = cur["last_texto"].rstrip().endswith((".", ":", "*"))
                    if acabado:
                        flush()
                        cur = {"tipo": "para", "pagina": pno, "lineas": [t], "last_y": y0, "last_p": pno, "last_texto": t, "body_x0": x0}
                    else:
                        cur["lineas"].append(t)
                        cur["last_y"] = y0
                        cur["last_p"] = pno
                        cur["last_texto"] = t
                        cur["body_x0"] = min(cur["body_x0"], x0)
                else:
                    cur["lineas"].append(t)
                    cur["last_y"] = y0
                    cur["last_p"] = pno
                    cur["last_texto"] = t
                    cur["body_x0"] = min(cur["body_x0"], x0)
        # Caso especial p. 17: lista con 5 líneas ("la renta personal," ... "impuesto sobre el valor añadido.") dentro de la 2.ª viñeta
    flush()
    return items


def titulo_desde_texto(texto: str, max_len: int = 115) -> str:
    primera = texto.split("\n\n")[0].strip()
    for m in re.finditer(r"(?:\.(?:\s|$)|:(?:\s|$))", primera):
        pos = m.start()
        if pos < 12 or pos > 135:
            continue
        pref = primera[:pos]
        if re.search(r"\b(?:etc|art|arts|núm|ee\.uu)$", pref, re.I):
            continue
        return pref.strip().rstrip(".,;:")
    if len(primera) <= max_len:
        return primera.rstrip(".,;:")
    corte = primera[:max_len].rsplit(" ", 1)[0].rstrip(".,;:")
    return corte + "…"


def construir(pdf_path: str) -> dict:
    doc = fitz.open(pdf_path)
    assert len(doc) == PAGINAS, f"Esperadas {PAGINAS} páginas, hay {len(doc)}"
    paginas = cargar_paginas_ocr()

    # Presentación: páginas 2-3 (INTRODUCCION)
    intro_items = extraer_parrafos_paginas(paginas, 2, 3)
    presentacion_texto = "\n\n".join(it["texto"] for it in intro_items if it["tipo"] != "heading")

    # Extraer bloques 1, 2 y 3 manualmente guiados por la estructura exacta de las páginas OCR
    # Para mantener claridad y precisión 100%, procesamos los párrafos de p. 4..27
    bloques_items = {
        1: extraer_parrafos_paginas(paginas, 4, 8),
        2: extraer_parrafos_paginas(paginas, 9, 24),
        3: extraer_parrafos_paginas(paginas, 25, 27),
    }

    bloques = [
        {"id": 1, "titulo": "La democracia, lo primero", "lema": "", "cita": "", "intro": "", "pagina": 4},
        {"id": 2, "titulo": "Cambiar la vida", "lema": "", "cita": "", "intro": "", "pagina": 9},
        {"id": 3, "titulo": "Abrir España al mundo", "lema": "", "cita": "", "intro": "", "pagina": 25},
    ]

    secciones: list[dict] = []
    medidas: list[dict] = []
    n_counter = 0

    def add_measure(bloque: int, sec_id: str, pagina: int, sub_idx: int | None, titulo: str, texto: str):
        nonlocal n_counter
        n_counter += 1
        cat = CATEGORIA_MEDIDA.get(n_counter, BLOQUE_CATEGORIA_BASE[bloque])
        busq = f"{titulo}\n{texto}"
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
            "colectivos": coincidencias(busq, COLECTIVOS),
            "palancas": coincidencias(busq, PALANCAS),
            "territorios": coincidencias(busq, TERRITORIOS),
            "cifras": [],
            "plazo": None,
            "deroga": None,
        })

    def add_sec(bloque: int, num: int, titulo: str, pagina: int, intro: str = "", subs: list[dict] | None = None) -> dict:
        s = {
            "id": f"{bloque}.{num}",
            "bloque": bloque,
            "titulo": titulo,
            "tituloFrase": titulo,
            "intro": intro,
            "pagina": pagina,
            "subapartados": subs or [],
        }
        secciones.append(s)
        return s

    # --- BLOQUE 1 (pp. 4-8) ---
    b1_paras = bloques_items[1]
    # Intro de bloque 1: los 4 párrafos de p. 4 bajo LA DEMOCRACIA, LO PRIMERO
    bloques[0]["intro"] = "\n\n".join(it["texto"] for it in b1_paras if it["pagina"] == 4 and it["tipo"] != "heading")

    # 1.1 Por una Constitución democrática (p. 5)
    s11 = add_sec(1, 1, "Por una Constitución democrática", 5)
    p5_const = [it for it in b1_paras if it["pagina"] == 5 and it["tipo"] != "heading"]
    # Primeros 3 párrafos antes de CONVIVIR EN LIBERTAD (los 2 últimos párrafos de p5_const pertenecen a 1.2)
    for it in p5_const[:3]:
        add_measure(1, s11["id"], 5, None, titulo_desde_texto(it["texto"]), it["texto"])

    # 1.2 Convivir en libertad, convivir en paz (p. 5-6)
    p6_items = [it for it in b1_paras if it["pagina"] == 6]
    # p5_const[6] ya absorbió "blecimiento de un Estatuto... fundamentales:" de p. 6; separa el prefijo de p. 6 si quedó algo
    estatuto_intro = p5_const[6]["texto"]
    s12 = add_sec(
        1, 2, "Convivir en libertad, convivir en paz", 5,
        intro="\n\n".join(it["texto"] for it in p5_const[3:5]),
        subs=[{"titulo": "Estatuto de Libertades", "intro": estatuto_intro}],
    )
    # Párrafo 6 de p. 5: resolución pacífica de antagonismos
    add_measure(1, s12["id"], 5, None, titulo_desde_texto(p5_const[5]["texto"]), p5_const[5]["texto"])
    # Página 6: los 19 derechos del Estatuto de Libertades
    for it in p6_items:
        add_measure(1, s12["id"], 6, 0, titulo_desde_texto(it["texto"]), it["texto"])

    # 1.3 Garantizar las libertades colectivas (p. 7-8)
    p7_items = [it for it in b1_paras if it["pagina"] == 7 and it["tipo"] != "heading"]
    p8_items = [it for it in b1_paras if it["pagina"] == 8 and it["tipo"] != "heading"]
    # En p.7 los 4 primeros párrafos son diagnóstico; los últimos 3 (El PSOE afirma..., El PSOE defiende..., Por ello el PSOE propone...) + 2 primeros de p.8 (antes de VOTAR PSOE) son propuestas
    s13 = add_sec(1, 3, "Garantizar las libertades colectivas", 7, intro="\n\n".join(it["texto"] for it in p7_items[:4]))
    for it in p7_items[4:]:
        add_measure(1, s13["id"], 7, None, titulo_desde_texto(it["texto"]), it["texto"])
    # En p.8 antes de VOTAR PSOE ES GARANTIZAR LA DEMOCRACIA hay 2 párrafos
    for it in p8_items[:2]:
        add_measure(1, s13["id"], 8, None, titulo_desde_texto(it["texto"]), it["texto"])

    # --- BLOQUE 2 (pp. 9-24) ---
    b2_items = bloques_items[2]
    # Reagrupar b2_items por cabecera de sección
    b2_secs: list[tuple[str, int, list[dict]]] = []
    cur_h = None
    cur_hp = 9
    cur_list: list[dict] = []
    for it in b2_items:
        if it["tipo"] == "heading":
            if cur_h is not None:
                b2_secs.append((cur_h, cur_hp, cur_list))
            cur_h = it["texto"]
            cur_hp = it["pagina"]
            cur_list = []
        else:
            cur_list.append(it)
    if cur_h is not None:
        b2_secs.append((cur_h, cur_hp, cur_list))

    # Las cabeceras introductorias (CAMBIAR LA VIDA, ELEGIR EN LIBERTAD, POR UNA NUEVA POLITICA,
    # ACABAR CON EL PARO..., LA ALTERNATIVA SOCIALISTA) nutren el intro del Bloque 2 salvo las secciones con propuestas
    b2_intro_parts: list[str] = []
    b2_sec_num = 0
    TITULOS_B2 = {
        "ADMINISTRAR HONESTAMENTE": "Administrar honestamente",
        "SUPERAR LA CRISIS ECONOMICA": "Superar la crisis económica",
        "EN DEFENSA DEL PLENO EMPLEO": "En defensa del pleno empleo",
        "LA SEGURIDAD SOCIAL": "La Seguridad Social",
        "LA REFORMA FISCAL": "La reforma fiscal",
        "LA REFORMA AGRARIA": "La reforma agraria",
        "LA VIVIENDA": "La vivienda",
        "LA ENSEÑANZA ES DEMOCRACIA": "La enseñanza es democracia",
        "EL SOCIALISMO ES CULTURA": "El socialismo es cultura",
        "EL SOCIALISMO ES CALIDAD DE VIDA": "El socialismo es calidad de vida",
        "LOS DERECHOS DE LA MUJER": "Los derechos de la mujer",
        "LA TERCERA EDAD": "La tercera edad",
        "LOS DERECHOS DE LA JUVENTUD": "Los derechos de la juventud",
        "EJERCITO Y PUEBLO": "Ejército y pueblo",
    }

    for htxt, hp, sec_items in b2_secs:
        key = re.sub(r"\s+", " ", htxt).strip()
        if key not in TITULOS_B2:
            for it in sec_items:
                b2_intro_parts.append(it["texto"])
            continue
        b2_sec_num += 1
        tit = TITULOS_B2[key]

        if key == "ADMINISTRAR HONESTAMENTE":
            # Última parte contiene la propuesta; todo el párrafo es conciso
            s = add_sec(2, b2_sec_num, tit, hp)
            txt = sec_items[0]["texto"]
            add_measure(2, s["id"], hp, None, "Restablecer la honestidad en los cargos públicos y acabar con la corrupción", txt)
        elif key == "SUPERAR LA CRISIS ECONOMICA":
            s = add_sec(2, b2_sec_num, tit, hp, intro="\n\n".join(it["texto"] for it in sec_items[:-1]))
            # El último párrafo contiene el compromiso fiscal/social ("Todos ellos necesitan... Los que más tienen deben pagar en mayor medida...")
            # Extraemos los 2 primeros párrafos como intro y el compromiso final
            p_last = sec_items[-1]
            add_measure(2, s["id"], p_last["pagina"], None, "Repartir con justicia el coste social de la crisis y que paguen más quienes más tienen", p_last["texto"])
        elif key == "EN DEFENSA DEL PLENO EMPLEO":
            # El primer párrafo es intro; los 8 bullets siguientes son medidas
            s = add_sec(2, b2_sec_num, tit, hp, intro=sec_items[0]["texto"])
            for it in sec_items[1:]:
                add_measure(2, s["id"], it["pagina"], None, titulo_desde_texto(it["texto"]), it["texto"])
        elif key == "LA SEGURIDAD SOCIAL":
            s = add_sec(2, b2_sec_num, tit, hp, intro=sec_items[1]["texto"])
            # El primer párrafo propone salario mínimo de 800 pesetas diarias + los 2 bullets
            add_measure(2, s["id"], sec_items[0]["pagina"], None, "Salario mínimo de 800 pesetas diarias", sec_items[0]["texto"])
            for it in sec_items[2:]:
                add_measure(2, s["id"], it["pagina"], None, titulo_desde_texto(it["texto"]), it["texto"])
        elif key == "LA REFORMA FISCAL":
            s = add_sec(2, b2_sec_num, tit, hp, intro=sec_items[0]["texto"])
            # Bullet 1: delito fiscal
            add_measure(2, s["id"], sec_items[1]["pagina"], None, titulo_desde_texto(sec_items[1]["texto"]), sec_items[1]["texto"])
            # Bullet 2 + las 5 vías (en sec_items[2:-1])
            vias_txt = sec_items[2]["texto"] + "\n\n" + "\n\n".join("– " + x["texto"] for x in sec_items[3:-1])
            add_measure(2, s["id"], sec_items[2]["pagina"], None, titulo_desde_texto(sec_items[2]["texto"]), vias_txt)
            # Párrafo final p. 18: elevar mínimo exento por rentas del trabajo personal
            add_measure(2, s["id"], sec_items[-1]["pagina"], None, "Elevar el mínimo exento por rentas del trabajo personal", sec_items[-1]["texto"])
        elif key == "LA REFORMA AGRARIA":
            s = add_sec(2, b2_sec_num, tit, hp, intro=sec_items[0]["texto"])
            for it in sec_items[1:]:
                add_measure(2, s["id"], it["pagina"], None, titulo_desde_texto(it["texto"]), it["texto"])
        elif key == "LA VIVIENDA":
            s = add_sec(2, b2_sec_num, tit, hp, intro=sec_items[0]["texto"])
            # Párrafo 2 ("El PSOE defenderá... vivienda social... política urbanística") + los 3 bullets inmediatos (p.19-20)
            add_measure(2, s["id"], sec_items[1]["pagina"], None, "Mayor intervención municipal en vivienda social y nueva política urbanística", sec_items[1]["texto"])
            # sec_items[2] es "Con carácter inmediato, el PSOE propone las siguientes medidas:"
            s["subapartados"].append({"titulo": "Medidas inmediatas", "intro": sec_items[2]["texto"]})
            for it in sec_items[3:]:
                add_measure(2, s["id"], it["pagina"], 0, titulo_desde_texto(it["texto"]), it["texto"])
        elif key == "LA ENSEÑANZA ES DEMOCRACIA":
            s = add_sec(2, b2_sec_num, tit, hp)
            # 4 párrafos con propuesta concreta (el 5.º es resumen valorativo)
            for it in sec_items[:4]:
                add_measure(2, s["id"], it["pagina"], None, titulo_desde_texto(it["texto"]), it["texto"])
            s["intro"] = ""
        elif key == "EL SOCIALISMO ES CULTURA":
            s = add_sec(2, b2_sec_num, tit, hp)
            for it in sec_items:
                add_measure(2, s["id"], it["pagina"], None, titulo_desde_texto(it["texto"]), it["texto"])
        elif key == "EL SOCIALISMO ES CALIDAD DE VIDA":
            s = add_sec(2, b2_sec_num, tit, hp)
            add_measure(2, s["id"], sec_items[0]["pagina"], None, "Vigilancia y sanción contra el deterioro del medio ambiente", sec_items[0]["texto"])
        elif key == "LOS DERECHOS DE LA MUJER":
            s = add_sec(2, b2_sec_num, tit, hp, intro=sec_items[0]["texto"])
            add_measure(2, s["id"], sec_items[1]["pagina"], None, "Igualdad salarial, de oportunidades y jurídica de la mujer", sec_items[1]["texto"])
        elif key == "LA TERCERA EDAD":
            s = add_sec(2, b2_sec_num, tit, hp, intro=sec_items[0]["texto"] + "\n\n" + sec_items[1]["texto"])
            for it in sec_items[2:]:
                add_measure(2, s["id"], it["pagina"], None, titulo_desde_texto(it["texto"]), it["texto"])
        elif key == "LOS DERECHOS DE LA JUVENTUD":
            s = add_sec(2, b2_sec_num, tit, hp, intro=sec_items[0]["texto"])
            for it in sec_items[1:]:
                add_measure(2, s["id"], it["pagina"], None, titulo_desde_texto(it["texto"]), it["texto"])
        elif key == "EJERCITO Y PUEBLO":
            s = add_sec(2, b2_sec_num, tit, hp, intro=sec_items[0]["texto"])
            for it in sec_items[1:]:
                add_measure(2, s["id"], it["pagina"], None, titulo_desde_texto(it["texto"]), it["texto"])

    bloques[1]["intro"] = "\n\n".join(b2_intro_parts)

    # --- BLOQUE 3 (pp. 25-27) ---
    b3_paras = [it for it in bloques_items[3] if it["tipo"] != "heading"]
    # Los 6 primeros párrafos (hasta "asume la responsabilidad de abrir Europa a España.") son marco e intro
    bloques[2]["intro"] = "\n\n".join(it["texto"] for it in b3_paras[:6])
    s31 = add_sec(3, 1, "Política exterior y presencia en Europa", 26)
    # Los párrafos 6..11 (Consejo de Europa, Comunidades Europeas, mundo árabe/Hispanoamérica, solidaridad cooperación, Gibraltar, control parlamentario/referéndum bases militares)
    for it in b3_paras[6:12]:
        add_measure(3, s31["id"], it["pagina"], None, titulo_desde_texto(it["texto"]), it["texto"])

    if TOTAL_MEDIDAS:
        assert len(medidas) == TOTAL_MEDIDAS, f"Esperadas {TOTAL_MEDIDAS} medidas, hay {len(medidas)}"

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
        "id": "psoe",
        "partido": "Partido Socialista Obrero Español",
        "siglas": "PSOE",
        "color": "#e30613",
        "colorClaro": "#f4a3a8",
        "resultados": ["psoe"],
        "vacio": False,
        "programa": "Socialismo es libertad",
        "subtitulo": "Programa electoral para las elecciones del 15 de junio de 1977",
        "elecciones": "Elecciones generales · 15 de junio de 1977",
        "pdf": "/programas/psoe-programa-15j-1977.pdf",
        "fuentePdf": FUENTE_PDF,
        "paginas": PAGINAS,
        "fechaPdf": "2006-04-05",
        "unidadMedida": "medida",
        "unidadMedidas": "medidas",
        "observaciones": [
            "El PDF oficial es un documento escaneado sin capa de texto (digitalizado el 2006-04-05). El texto procede de reconocimiento óptico de caracteres (OCR) revisado manualmente contra las páginas originales.",
            f"El folleto organiza el programa en tres grandes bloques temáticos sin numerar sus propuestas: aquí se recogen {len(medidas)} medidas (apartados programáticos, puntos del Estatuto de Libertades y listas de medidas sectoriales) numeradas del 1 al {len(medidas)} por su orden.",
        ],
        "presentacion": {
            "titulo": "Introducción",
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
        print("Uso: python scripts/extract_psoe_1977.py <pdf> <salida.json> [--render] [--depurar <volcado.txt>]")
        sys.exit(1)
    pdf_path = sys.argv[1]
    out_path = sys.argv[2]
    if "--render" in sys.argv:
        render_y_ocr(pdf_path)
    depurar = None
    if "--depurar" in sys.argv:
        idx = sys.argv.index("--depurar")
        depurar = sys.argv[idx + 1]

    data = construir(pdf_path)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {out_path}: {len(data['bloques'])} bloques, {len(data['secciones'])} secciones, {len(data['medidas'])} medidas")

    if depurar:
        lines = []
        lines.append("=== PRESENTACION ===")
        lines.append(data["presentacion"]["texto"])
        lines.append("\n=== MEDIDAS ===")
        for m in data["medidas"]:
            lines.append(f"#{m['n']} [B{m['bloque']} S{m['seccion']} p.{m['pagina']} cat={m['categoria']}] ({m['subapartado'] if m['subapartado'] is not None else '-'})")
            lines.append(f"  TIT: {m['titulo']}")
            lines.append(f"  TXT: {m['texto']}")
            lines.append("")
        Path(depurar).write_text("\n".join(lines), encoding="utf-8")
        print(f"Volcado en {depurar}")


if __name__ == "__main__":
    main()
