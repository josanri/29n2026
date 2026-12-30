"""Extrae el programa del PSOE para las elecciones generales del 1 de marzo de 1979.

El PDF oficial (34 páginas) es un escaneo sin capa de texto, leído con el motor OCR de
Windows (es-ES) sobre imágenes a 300 dpi (`.cache/1979/psoe-ocr/d300/`):
- Página 1: portada («Programa Elecciones 79 PSOE»).
- Páginas 2-4 (numeración impresa 1-3): «INTRODUCCION».
- Páginas 5-12 (impresas 4-10, saltando p.8 del PDF que duplica la p.6 impresa): Bloque I, «Economía» (7 secciones).
- Páginas 13-20 (impresas 11-17, reordenando p.19 [p.16] antes de p.20 [p.17] y saltando p.18 que duplica la p.17): Bloque II, «Política» (7 secciones).
- Páginas 21-33 (impresas 18-30): Bloque III, «Bienestar social» (12 secciones).
- Página 34: contraportada.

Uso: python scripts/extract_psoe_1979.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
OCR_DIR = ROOT / ".cache" / "1979" / "psoe-ocr" / "d300"
PAGINAS = 34
FUENTE_PDF = "https://www.psoe.es/transparencia/informacion-politica-organizativa/programa/"

GUIONES_COMPUESTOS = (
    "socio-", "técnico-", "político-", "económico-",
)

# Secuencia canónica de páginas del PDF para evitar las dos hojas duplicadas (p.8 y p.18)
# y respetar la numeración impresa (p.19 = pág. impresa 16 antes que p.20 = pág. impresa 17).
ORDEN_PAGINAS_CUERPO = (
    list(range(5, 8))
    + list(range(9, 18))
    + [19, 20]
    + list(range(21, 34))
)

OCR_FIXES = [
    (r"\bEI\b", "El"),
    (r"\beI\b", "el"),
    (r"\b10 (?=(?:ratificaba|sancionaba|hicieron|cual|más|regule|establecido|referente|contrario|que|son|podríamos|transformaremos)\b)", "lo "),
    (r"\bpresentanlos\b", "presentamos"),
    (r"\bimprencindibles\b", "imprescindibles"),
    (r"\bHepnos defenclido\b", "Hemos defendido"),
    (r"\bentis\b", "más"),
    (r"\bnatitrtlle:a\b", "naturaleza"),
    (r"\bpi'0tagonistas\b", "protagonistas"),
    (r"\be»tá en nuestras pero\b", "está en nuestras manos, pero"),
    (r"trabajadores-\s*las", "trabajadores,"),
    (r"\bde «obra\b", "de sobra"),
    (r"colectivo<", "colectivos"),
    (r"incretblemente", "increíblemente"),
    (r"e/ paro", "el paro"),
    (r"\(lican:ar", "alcanzar"),
    (r"\bnacis justa\b", "más justa"),
    (r"e\.xtraordinarias", "extraordinarias"),
    (r"\bbarri os\b", "barrios"),
    (r"\betc\. e\. ,", "etc.,"),
    (r"\bla» (?=participación|nuevas|Cortes|proposiciones)\b", "las "),
    (r"participación", "participación"),
    (r"\bCQjas\b", "Cajas"),
    (r"\bprivadas que\b", "privada, que"),
    (r"\bAgmpará\b", "Agrupará"),
    (r"\bque «e\b", "que se"),
    (r"\bdecitsiones\b", "decisiones"),
    (r"\bestableccr\b", "establecer"),
    (r"\bcuotidiana\b", "cotidiana"),
    (r"\bguardia< civiles\b", "guardias civiles"),
    (r"\bloq riesgos\b", "los riesgos"),
    (r"\bfuncione«", "funciones"),
    (r"\bposibilidade«\b", "posibilidades"),
    (r"\btrabajadore«\b", "trabajadores"),
    (r"\buno\.s\b", "unos"),
    (r"\bI NI\b", "INI"),
    (r"^s\s+Clarificación", "Clarificación"),
    (r"equipamientos-$", "equipamientos."),
    (r"administraciones autonómicas,$", "administraciones autonómicas."),
    (r"relacionados con este tema,$", "relacionados con este tema."),
    (r"profesiones sanitarias,$", "profesiones sanitarias."),
    (r"por ley,$", "por ley."),
    (r"legal existente,$", "legal existente."),
    (r"fijar por ley,$", "fijar por ley."),
    (r"\*laboral", "laboral"),
    (r"\bno tienen$", "no tienen"),
    (r"\bPS\(\)E\b", "PSOE"),
    (r"\bno puede de nuestros\b", "no puede desvincularse de nuestros"),
    (r"\bpopular\. incapacitado\b", "popular, estará incapacitado"),
    (r"\bs;obre\b", "sobre"),
    (r"\btod0'S\b", "todos"),
    (r"\bKindical\b", "sindical"),
    (r"\beoatuto\b", "estatuto"),
    (r"\bdetccho\b", "derecho"),
    (r"\btrabi\\ja-?dores\b", "trabajadores"),
    (r"«entatividad", "sentatividad"),
    (r"\blat<\b", "las"),
    (r"\btrabqjo\b", "trabajo"),
    (r"\ba«peeto\b", "aspecto"),
    (r"\beonGstirein\b", "consistirán"),
    (r"\bprofeGonalizadas\b", "profesionalizadas"),
    (r"\bbloque<\b", "bloques"),
    (r"\bl\.»lítica\b", "política"),
    (r"\bterritor'iales\b", "territoriales"),
    (r"\bpúblico<\b", "públicos"),
    (r"\bdiscri/ninación\b", "discriminación"),
    (r"\bsiste/llil\b", "sistema"),
    (r"\badrninistraciÓn\b", "administración"),
    (r"\bvent'Aias\b", "ventajas"),
    (r"\bcrátiea\b", "crática"),
    (r"\bdisminuídos\b", "disminuidos"),
    (r"\bcicio único\b", "ciclo único"),
    (r"\bde superior\b", "de enseñanza superior"),
    (r"\bcortom medio\b", "corto, medio"),
    (r"\bau tonomía\b", "autonomía"),
    (r"\bReestmcturaeión\b", "Reestructuración"),
    (r"\btrabuio\b", "trabajo"),
    (r"\bposibilidade«\b", "posibilidades"),
    (r"\buno\.s porcentajes\b", "unos porcentajes"),
    (r"\bIe<,", "les,"),
    (r"\bla»\b", "las"),
    (r"\bpolitica\b", "política"),
    (r"\bdinamica\b", "dinámica"),
    (r"\bcardiovasculares j\.", "cardiovasculares)."),
    (r"\bservicio militar\.—\s*", "servicio militar."),
    (r"\bEn los ámbitos\b", "en los ámbitos"),
    (r"^[-—]+\s*", ""),
    (r"^—s\s+", ""),
    (r"^—\s*", ""),
    (r"^-\s+", ""),
    (r"\s+([,.;:])", r"\1"),
    (r" {2,}", " "),
]

BLOQUE_CATEGORIA_BASE = {
    1: "empleo",
    2: "democracia",
    3: "social",
}

SECCION_CATEGORIA = {
    "1.1": "empleo",
    "1.2": "fiscalidad",
    "1.3": "fiscalidad",
    "1.4": "fiscalidad",
    "1.5": "rural",
    "1.6": "innovacion",
    "1.7": "energia",
    "2.1": "seguridad",
    "2.2": "democracia",
    "2.3": "territorio",
    "2.4": "administracion",
    "2.5": "empleo",
    "2.6": "defensa",
    "2.7": "exterior",
    "3.1": "sanidad",
    "3.2": "social",
    "3.3": "energia",
    "3.4": "educacion",
    "3.5": "identidad",
    "3.6": "vivienda",
    "3.7": "infraestructuras",
    "3.8": "inmigracion",
    "3.9": "social",
    "3.10": "familia",
    "3.11": "social",
    "3.12": "social",
}

CATEGORIA_EXCEPCIONES = {
    # Ajustes finos dentro de secciones mixtas
    "1.2": [
        (r"arancelari|cuantitativa|comercio|consumidor|cooperativas de consumo|comerciantes|equipamientos comerciales", "innovacion"),
        (r"precios|Junta Superior", "administracion"),
        (r"salarial|salario mínimo|convenios|Seguridad Social", "empleo"),
    ],
    "2.2": [
        (r"trabajadores|sindical", "empleo"),
        (r"divorcio|Código Civil", "justicia"),
        (r"Municipios|Régimen Local", "territorio"),
        (r"enseñanza|universitaria", "educacion"),
        (r"poder judicial", "justicia"),
        (r"Objeción de conciencia", "defensa"),
    ],
    "3.4": [
        (r"investigación|científica|CSIC|Consejo Superior de Investigaciones", "innovacion"),
    ],
    "3.5": [
        (r"\bdeporte|deportiv|Consejo Superior de Deportes|MUNDIAL-82\b", "social"),
        (r"\bturismo|turístic|costa|estaciones de montaña|parques naturales\b", "rural"),
    ],
    "3.6": [
        (r"\baguas\b|\bportuarias\b|\bautopistas\b|\bcarreteras\b", "infraestructuras"),
        (r"\bcostas\b|\bcontaminación\b", "energia"),
    ],
    "3.7": [
        (r"\bcomunicaciones\b|\bpostales\b|\btelecomunicación\b|\binformática\b", "innovacion"),
        (r"\bpesca\b|\bpesquera\b|\bpescadores\b|\bmarisqueo\b", "rural"),
    ],
    "3.10": [
        (r"empleo juvenil|subsidio de desempleo|formación profesional|sindicaci[oó]n|salarial|plantilla", "empleo"),
        (r"servicio militar", "defensa"),
    ],
    "3.11": [
        (r"residencias|viviendas de protección oficial", "vivienda"),
        (r"impuestos municipales", "fiscalidad"),
        (r"transportes", "infraestructuras"),
        (r"geriatría", "sanidad"),
    ],
    "3.12": [
        (r"empleo|plantillas|desgravaciones", "empleo"),
        (r"asistencia sanitaria|readaptación", "sanidad"),
        (r"urbanismo|acceso", "infraestructuras"),
    ],
}

CIFRAS_PAT = [
    ("1.000.000", "personas paradas", "cifra de paro denunciada", "más de un millón de parados"),
    ("250.000", "personas paradas", "incremento del paro en 1978", "en 1978 los trabajadores sin empleo han aumentado en 250.000"),
    ("50.000", "habitantes", "umbral para crear agencias tributarias locales", "más de 50.000 habitantes"),
    ("2 años", "plazo", "plan para eliminar el déficit de puestos escolares en EGB y Bachillerato", "acabar en dos años"),
    ("18 años", "edad", "mayoría de edad y límite de escolarización", "dieciocho años"),
]

# Detectar cabeceras de sección y subapartado
BLOQUE_HEADERS = {"ECONOMIA", "ECONO.MIA", "POLITICA", "BIENESTAR SOCIAL"}
SECTION_RE = re.compile(r"^(\d{1,2})\.\s+([A-ZÁÉÍÓÚÑÜ\s,\.]+)$")

SUBAPARTADOS_CONOCIDOS = {
    "Una política comercial",
    "Un control de precios",
    "Un control de rentas",
    "Una política presupuestaria",
    "La defensa del consumidor",
    "Política de rentas",
    "Objetivos",
    "Medidas",
    "La racionalización de las Fuerzas de Orden Público",
    "Los planes políticos consistirán:",
    "Estos planes se basan en:",
    "Una política exterior que defienda los intereses nacionales.",
    "Una política exterior democrática.",
    "Una política exterior europea.",
    "Una política exterior autónoma.",
    "Una l.»lítica exterior europea.",
    "En el plano legislativo.",
    "En el plano organizativo",
    "En el plano de las acciones sanitarias generales",
    "Campañas sanitarias",
    "Democratización de la enseñanza.",
    "Lucha contra la discriminación social en la enseñanza.",
    "Lucha contra la discri/ninación social en la enseñanza.",
    "Mejora de la calidad de enseñanza.",
    "Incorporación del Profesorado a renovación del siste/llil educativo.",
    "Incorporación del Profesorado a la renovación del sistema educativo.",
    "Reforma de la administración educativa.",
    "Refórma de la adrninistraciÓn educativa.",
    "Reforma universitaria",
    "Politica científica",
    "Política científica",
    "Deporte",
    "En relación con el MUNDIAL-82, los socialistas proponemos:",
    "Turismo",
    "Política pesquera",
    "— Política de empleo juvenil y derechos socio-económicos:",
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


def cargar_paginas_ocr() -> dict[int, list[dict]]:
    paginas: dict[int, list[dict]] = {}
    for pno in range(1, PAGINAS + 1):
        jf = OCR_DIR / f"p{pno:03d}.json"
        if not jf.exists():
            raise FileNotFoundError(f"Falta {jf}")
        raw = json.loads(jf.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            raw = [raw]
        # p023 has stray "2." / "3." sorted oddly if y0 out of order -> sort by y0, x0
        raw.sort(key=lambda r: (r["y0"], r["x0"]))
        lines = []
        for r in raw:
            t = r["t"].strip()
            if r["y0"] > 2300 and re.fullmatch(r"\d{1,2}", t):
                continue
            if t in ("|", "—", "•") and (r["x1"] - r["x0"]) < 30:
                continue
            if pno == 22 and t == "cas":
                t = "cas."
                r = {**r, "t": t}
            lines.append(r)
        # Re-inyectar "2. SEGURIDAD SOCIAL" y "3. MEDIO AMBIENTE" en p023 donde "2." y "3." están separados a la izquierda
        if pno == 23:
            cleaned = []
            for r in lines:
                if r["t"].strip() in ("2.", "3.") and r["x0"] < 100:
                    continue
                if r["t"].strip() == "SEGURIDAD SOCIAL":
                    r = {**r, "t": "2. SEGURIDAD SOCIAL"}
                elif r["t"].strip() == "MEDIO AMBIENTE":
                    r = {**r, "t": "3. MEDIO AMBIENTE"}
                cleaned.append(r)
            lines = cleaned
        paginas[pno] = lines
    return paginas


def es_sub_conocido(t: str) -> bool:
    tl = limpiar_ocr(t).rstrip(".:").lower()
    for s in SUBAPARTADOS_CONOCIDOS:
        if tl == limpiar_ocr(s).rstrip(".:").lower():
            return True
    return False


def extraer_items(paginas: dict[int, list[dict]], seq: list[int]) -> list[dict]:
    items: list[dict] = []
    cur: dict | None = None
    list_context = False

    def flush():
        nonlocal cur
        if cur is not None:
            cur["texto"] = unir_lineas(cur["lineas"])
            items.append(cur)
            cur = None

    for pno in seq:
        lines = paginas[pno]
        # Margen izquierdo base del texto corrido en la página
        x0s = [r["x0"] for r in lines if len(r["t"].strip()) > 15 and not r["t"].strip().startswith(("—", "-", "a)", "b)"))]
        left_margin = min(x0s) if x0s else 120
        right_edge = max((r["x1"] for r in lines if len(r["t"].strip()) > 15), default=1530)

        for r in lines:
            t = r["t"].strip()
            x0, y0, x1 = r["x0"], r["y0"], r["x1"]

            # 1. Bloque en mayúsculas
            if t.replace(".", "").strip() in ("ECONOMIA", "POLITICA", "BIENESTAR SOCIAL") and len(t) <= 22:
                flush()
                list_context = False
                items.append({"tipo": "bloque", "pagina": pno, "texto": limpiar_ocr(t)})
                continue

            # 2. Cabecera de sección numerada "N. TITULO"
            m_sec = SECTION_RE.match(t)
            if m_sec and y0 < 2300:
                flush()
                list_context = False
                items.append({"tipo": "seccion", "pagina": pno, "num": int(m_sec.group(1)), "texto": limpiar_ocr(t)})
                continue

            # 3. Subapartado conocido
            if es_sub_conocido(t):
                flush()
                list_context = True
                items.append({"tipo": "subapartado", "pagina": pno, "texto": limpiar_ocr(t).rstrip(".:")})
                continue

            # Detectar viñetas explícitas o implícitas (OCR a veces omite el "— " pero mantiene la sangría x0 >= left_margin + 90)
            has_dash = bool(re.match(r"^(?:[-—]+—?|—s|a\)|b\))\s+", t))
            if pno == 27 and t.startswith("a)"):
                has_dash = True
            dy = (y0 - cur["last_y"]) if (cur is not None and pno == cur["last_p"]) else 999
            prev_ended = cur is not None and cur["last_t"].rstrip().endswith((".", ":", ","))
            prev_period = cur is not None and cur["last_t"].rstrip().endswith((".", ":"))
            prev_short = cur is not None and cur["last_x1"] < (right_edge - 150)

            in_bullet_zone = list_context or (cur is not None and cur["tipo"] == "bullet")
            is_inner_para_bullet = (
                (pno == 7 and "Dicho organismo se fundamentará" in t)
                or (pno == 25 and t.startswith("La Formación Profesional posterior"))
            )
            prose_starters = (
                "Este tema", "Es un tema", "Pero sólo", "Queremos hacer", "En la lucha",
                "Los planes", "Mientras estas", "Fundamentalmente", "Se desarrollará",
                "Respecto a la", "El PSOE", "Es necesario", "A fin de", "En el contexto",
                "En relación con", "En el turismo", "La política", "En el aspecto",
                "Nuestro Gobierno", "En definitiva", "La investigación y desarrollo",
                "Se propugnará", "Integración social", "Participación democrática", "Creación de una comisión",
            )
            # Algunas líneas en p032 ("Derechos de sindicación...") y p027 ("En el contexto...") tienen coma en OCR en vez de punto
            forced_bullet = (
                (pno == 32 and t.startswith("No discriminación salarial"))
                or (pno == 33 and t.startswith(("Se crearán servicios de geriatría", "Se concederá un cupo preferente")))
                or (pno == 12 and t.startswith("La investigación y desarrollo"))
            )

            implicit_bullet = (
                not is_inner_para_bullet
                and (
                    forced_bullet
                    or (
                        in_bullet_zone
                        and x0 >= left_margin + 90
                        and (cur is None or prev_period or (pno == 19 and t.startswith("Elaboración de un plan")))
                        and re.match(r"^[A-ZÁÉÍÓÚÑ]", t)
                        and not t.startswith(prose_starters)
                        and not (pno == 13 and "En la lucha" in t)
                    )
                )
            )
            first_after_colon = (
                cur is not None
                and cur["tipo"] == "para"
                and cur["last_t"].rstrip().endswith(":")
                and x0 >= left_margin + 85
                and re.match(r"^[A-ZÁÉÍÓÚÑ]", t)
            )
            new_para = (
                cur is not None
                and not has_dash
                and not implicit_bullet
                and not first_after_colon
                and (
                    (pno == cur["last_p"] and (dy > 62 or (prev_ended and x0 >= left_margin + 40 and prev_short) or t.startswith(("Es un tema importante", "Este tema no puede", "Pero sólo", "Queremos hacer", "En la lucha", "Los planes policiales", "Mientras estas medidas", "La política de rentas", "En el turismo de interior"))))
                    or (pno != cur["last_p"] and prev_period and (x0 >= left_margin + 40 or cur["tipo"] == "bullet"))
                    or (pno != cur["last_p"] and t.startswith(prose_starters))
                )
            )

            if has_dash or implicit_bullet or first_after_colon:
                flush()
                list_context = True
                cur = {"tipo": "bullet", "pagina": pno, "lineas": [t], "last_y": y0, "last_x1": x1, "last_p": pno, "last_t": t}
            elif cur is None or new_para:
                flush()
                if t.rstrip().endswith(":"):
                    list_context = True
                elif not (pno == 28 and t.startswith("En el turismo")):
                    list_context = False
                cur = {"tipo": "para", "pagina": pno, "lineas": [t], "last_y": y0, "last_x1": x1, "last_p": pno, "last_t": t}
            else:
                if cur["last_t"].rstrip().endswith(":") and x0 >= left_margin + 85:
                    flush()
                    list_context = True
                    cur = {"tipo": "bullet", "pagina": pno, "lineas": [t], "last_y": y0, "last_x1": x1, "last_p": pno, "last_t": t}
                else:
                    if is_inner_para_bullet:
                        cur["lineas"].append("\n" + t)
                    else:
                        cur["lineas"].append(t)
                    cur["last_y"] = y0
                    cur["last_x1"] = x1
                    cur["last_p"] = pno
                    cur["last_t"] = t
                    if t.rstrip().endswith(":"):
                        list_context = True

    flush()
    return items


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


def clasificar(sec_id: str, texto: str, bloque: int) -> str:
    for pat, cat in CATEGORIA_EXCEPCIONES.get(sec_id, []):
        if re.search(pat, texto, re.I):
            return cat
    return SECCION_CATEGORIA.get(sec_id, BLOQUE_CATEGORIA_BASE[bloque])


def construir(pdf_path: str) -> dict:
    doc = fitz.open(pdf_path)
    assert len(doc) == PAGINAS, f"Esperadas {PAGINAS} páginas, hay {len(doc)}"
    paginas = cargar_paginas_ocr()

    # Presentación: pp. 2-4
    intro_items = extraer_items(paginas, [2, 3, 4])
    presentacion_texto = "\n\n".join(it["texto"] for it in intro_items if it["texto"] != "INTRODUCCION")

    items = extraer_items(paginas, ORDEN_PAGINAS_CUERPO)

    bloques = [
        {"id": 1, "titulo": "Economía", "lema": "", "cita": "", "intro": "", "pagina": 5},
        {"id": 2, "titulo": "Política", "lema": "", "cita": "", "intro": "", "pagina": 13},
        {"id": 3, "titulo": "Bienestar social", "lema": "", "cita": "", "intro": "", "pagina": 21},
    ]

    secciones: list[dict] = []
    medidas: list[dict] = []
    n_counter = 0

    cur_bloque = 1
    cur_sec: dict | None = None
    cur_sub_idx: int | None = None
    seen_measure_in_sec = False

    BLOQUE_MAP = {"ECONOMIA": 1, "POLITICA": 2, "BIENESTAR SOCIAL": 3}

    # Párrafos que introducen listas o cierran sin ser medida concreta se quedan en intro del bloque o sección
    for it in items:
        tp = it["tipo"]
        txt = it["texto"].replace("\n ", "\n\n")
        pno = it["pagina"]

        if tp == "bloque":
            cur_bloque = BLOQUE_MAP[txt.replace(".", "").upper()]
            cur_sec = None
            cur_sub_idx = None
            seen_measure_in_sec = False
            continue

        if tp == "seccion":
            m = SECTION_RE.match(it["texto"])
            snum = int(m.group(1))
            stitle = m.group(2).strip().capitalize()
            # Ajustar capitalización de nombres de sección
            MAP_TIT = {
                "1.1": "El paro",
                "1.2": "Los precios y la inflación",
                "1.3": "El sistema financiero",
                "1.4": "Hacienda",
                "1.5": "Agricultura",
                "1.6": "Industria",
                "1.7": "Energía",
                "2.1": "La seguridad ciudadana",
                "2.2": "El desarrollo de la Constitución",
                "2.3": "El proceso autonómico",
                "2.4": "La reforma de la Administración",
                "2.5": "El marco de relaciones laborales",
                "2.6": "Defensa nacional",
                "2.7": "Política internacional",
                "3.1": "Salud pública",
                "3.2": "Seguridad Social",
                "3.3": "Medio ambiente",
                "3.4": "Educación",
                "3.5": "Cultura, deporte y turismo",
                "3.6": "Vivienda, obras públicas y urbanismo",
                "3.7": "Transportes y comunicaciones",
                "3.8": "Emigración",
                "3.9": "La mujer",
                "3.10": "La juventud",
                "3.11": "Los jubilados y pensionistas",
                "3.12": "Los minusválidos",
            }
            sid = f"{cur_bloque}.{snum}"
            cur_sec = {
                "id": sid,
                "bloque": cur_bloque,
                "titulo": MAP_TIT.get(sid, stitle),
                "tituloFrase": MAP_TIT.get(sid, stitle),
                "intro": "",
                "pagina": pno,
                "subapartados": [],
            }
            secciones.append(cur_sec)
            cur_sub_idx = None
            seen_measure_in_sec = False
            continue

        if cur_sec is None:
            # Intro del bloque antes de la primera sección
            b = bloques[cur_bloque - 1]
            b["intro"] = (b["intro"] + "\n\n" + txt).strip()
            continue

        if tp == "subapartado":
            cur_sec["subapartados"].append({"titulo": txt, "intro": ""})
            cur_sub_idx = len(cur_sec["subapartados"]) - 1
            continue

        # Decide si el elemento es intro/transición o medida concreta
        is_bullet = tp == "bullet"
        ends_colon = txt.rstrip().endswith(":")
        is_transicion = (
            ends_colon
            or txt.startswith(("Es un tema importante", "Este tema no puede", "Pero sólo con esas medidas", "Queremos hacer una llamada", "El PSOE cuenta con una estrategia", "Fundamentalmente la ley contra el paro", "Los acuerdos deben fijar"))
        )
        # Párrafos que contienen compromisos explícitos fuera de listas de viñetas (Política internacional, Turismo interior, Emigración, etc.)
        es_compromiso_prosa = (
            not is_bullet
            and not is_transicion
            and (
                (cur_sec["id"] == "2.7" and cur_sub_idx is not None)
                or (cur_sec["id"] == "3.5" and cur_sub_idx == 2 and "En el turismo" in txt)
                or (cur_sec["id"] == "3.8" and re.match(r"^(?:Integración social|Participación democrática|Creación de una comisión)", txt))
                or (cur_sec["id"] == "1.1" and txt.startswith("Mientras estas medidas surtan efecto"))
                or (cur_sec["id"] == "1.2" and txt.startswith("La política de rentas debe basarse"))
                or (cur_sec["id"] == "3.4" and cur_sub_idx == 6 and txt.startswith("Se propugnará una política de investigación"))
            )
        )

        if is_bullet or es_compromiso_prosa:
            seen_measure_in_sec = True
            n_counter += 1
            tit = titulo_desde_texto(txt)
            cat = clasificar(cur_sec["id"], txt, cur_bloque)
            busq = f"{tit}\n{txt}"
            # Extraer cifras
            cifras = []
            for val, unit, desc, ctx in CIFRAS_PAT:
                if ctx in txt and ctx not in cifras:
                    cifras.append(ctx)
            plazo = "Dos años" if "en dos años" in txt.lower() else ("A corto plazo" if "a corto plazo" in txt.lower() else None)
            medidas.append({
                "n": n_counter,
                "bloque": cur_bloque,
                "seccion": cur_sec["id"],
                "pagina": pno,
                "subapartado": cur_sub_idx,
                "titulo": tit,
                "tituloFrase": tit,
                "texto": txt,
                "oculta": False,
                "categoria": cat,
                "colectivos": coincidencias(busq, COLECTIVOS),
                "palancas": coincidencias(busq, PALANCAS),
                "territorios": coincidencias(busq, TERRITORIOS),
                "cifras": cifras,
                "plazo": plazo,
                "deroga": None,
            })
        else:
            # Texto de introducción o puente
            if cur_sub_idx is not None and not cur_sec["subapartados"][cur_sub_idx]["intro"] and not ends_colon and not seen_measure_in_sec:
                cur_sec["subapartados"][cur_sub_idx]["intro"] = txt
            elif cur_sub_idx is not None and ends_colon and not cur_sec["subapartados"][cur_sub_idx]["intro"]:
                cur_sec["subapartados"][cur_sub_idx]["intro"] = txt
            elif not seen_measure_in_sec:
                cur_sec["intro"] = (cur_sec["intro"] + "\n\n" + txt).strip()

    # Cifras y plazos globales del programa
    cifras_globales = []
    plazos_globales = []
    for m in medidas:
        for ctx in m["cifras"]:
            for val, unit, desc, pat_ctx in CIFRAS_PAT:
                if pat_ctx == ctx:
                    cifras_globales.append({"valor": val, "unidad": unit, "texto": desc, "contexto": ctx, "medida": m["n"]})
        if m["plazo"]:
            plazos_globales.append({"plazo": m["plazo"], "texto": m["titulo"], "medida": m["n"]})

    # Añadir las cifras mencionadas en las introducciones de sección si no están ya en medidas (p.ej. 1.000.000 parados / 250.000 en El paro intro -> o las ya detectadas en medidas)
    return {
        "id": "psoe",
        "partido": "Partido Socialista Obrero Español",
        "siglas": "PSOE",
        "color": "#e30613",
        "colorClaro": "#f4a3a8",
        "resultados": ["psoe"],
        "vacio": False,
        "programa": "Programa Elecciones 79",
        "subtitulo": "Programa electoral para las elecciones generales del 1 de marzo de 1979",
        "elecciones": "Elecciones generales · 1 de marzo de 1979",
        "pdf": "/programas/psoe-programa-1m-1979.pdf",
        "fuentePdf": FUENTE_PDF,
        "paginas": PAGINAS,
        "fechaPdf": "2011-04-07",
        "unidadMedida": "medida",
        "unidadMedidas": "medidas",
        "observaciones": [
            "El PDF oficial es un documento escaneado sin capa de texto (creado el 2011-04-07). El texto procede de reconocimiento óptico de caracteres (OCR) revisado contra las páginas originales; la copia web se optimizó para quedar por debajo de 3 MB manteniendo las 34 páginas.",
            "El escaneo original duplica la página impresa 6 (páginas 7 y 8 del PDF) y la página impresa 17 (páginas 18 y 20 del PDF, situando una copia antes de la página impresa 16 en la página 19). El extractor sigue el orden impreso y omite las dos páginas duplicadas para no repetir propuestas.",
            f"El programa se divide en tres grandes bloques («Economía», «Política» y «Bienestar social») con 26 apartados temáticos y {len(medidas)} medidas y compromisos programáticos numerados del 1 al {len(medidas)} por su orden.",
        ],
        "presentacion": {
            "titulo": "Introducción",
            "texto": presentacion_texto,
        },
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
        print("Uso: python scripts/extract_psoe_1979.py <pdf> <salida.json> [--depurar <volcado.txt>]")
        sys.exit(1)
    pdf_path, out_path = sys.argv[1], sys.argv[2]
    depurar = None
    if "--depurar" in sys.argv:
        depurar = sys.argv[sys.argv.index("--depurar") + 1]
    data = construir(pdf_path)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {out_path}: {len(data['bloques'])} bloques, {len(data['secciones'])} secciones, {len(data['medidas'])} medidas, {len(data['cifras'])} cifras, {len(data['plazos'])} plazos")
    if depurar:
        lines = ["=== PRESENTACION ===", data["presentacion"]["texto"], "\n=== MEDIDAS ==="]
        for m in data["medidas"]:
            lines.append(f"#{m['n']} [B{m['bloque']} S{m['seccion']} p.{m['pagina']} cat={m['categoria']}] ({m['subapartado'] if m['subapartado'] is not None else '-'})")
            lines.append(f"  TIT: {m['titulo']}")
            lines.append(f"  TXT: {m['texto']}\n")
        Path(depurar).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
