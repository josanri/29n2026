"""Extrae `candidaturas.json` de las proclamaciones del BOE que solo existen en PDF (1982-2004).

Los PDF de esos años tienen una capa de texto (OCR del BOE), sin XML. El formato es el de las demás
elecciones: por provincia, «CONGRESO DE LOS DIPUTADOS» y «SENADO», con listas numeradas y suplentes.

Uso: python scripts/extract_candidaturas_pdf.py <año> <pdf> [<pdf>...]
  Descarga antes los PDF (url_pdf de https://www.boe.es/diario_boe/xml.php?id=BOE-A-...).
  Escribe public/<año>/generales/datos-electorales/candidaturas.json y avisa de lo que no encaja.
"""
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]

PROVINCES = {
    "01": ("Araba/Álava", ["ALAVA", "ARABA", "ARABA ALAVA"]),
    "02": ("Albacete", ["ALBACETE"]),
    "03": ("Alicante", ["ALICANTE", "ALACANT"]),
    "04": ("Almería", ["ALMERIA"]),
    "05": ("Ávila", ["AVILA"]),
    "06": ("Badajoz", ["BADAJOZ"]),
    "07": ("Illes Balears", ["BALEARES", "ILLES BALEARS", "ISLAS BALEARES"]),
    "08": ("Barcelona", ["BARCELONA"]),
    "09": ("Burgos", ["BURGOS"]),
    "10": ("Cáceres", ["CACERES"]),
    "11": ("Cádiz", ["CADIZ"]),
    "12": ("Castellón", ["CASTELLON", "CASTELLO"]),
    "13": ("Ciudad Real", ["CIUDAD REAL"]),
    "14": ("Córdoba", ["CORDOBA"]),
    "15": ("A Coruña", ["A CORUNA", "LA CORUNA", "CORUNA", "CORUNA LA", "CORUNA A"]),
    "16": ("Cuenca", ["CUENCA"]),
    "17": ("Girona", ["GIRONA", "GERONA"]),
    "18": ("Granada", ["GRANADA"]),
    "19": ("Guadalajara", ["GUADALAJARA"]),
    "20": ("Gipuzkoa", ["GUIPUZCOA", "GIPUZKOA"]),
    "21": ("Huelva", ["HUELVA"]),
    "22": ("Huesca", ["HUESCA"]),
    "23": ("Jaén", ["JAEN"]),
    "24": ("León", ["LEON"]),
    "25": ("Lleida", ["LLEIDA", "LERIDA"]),
    "26": ("La Rioja", ["LA RIOJA", "RIOJA"]),
    "27": ("Lugo", ["LUGO"]),
    "28": ("Madrid", ["MADRID"]),
    "29": ("Málaga", ["MALAGA"]),
    "30": ("Murcia", ["MURCIA"]),
    "31": ("Navarra", ["NAVARRA"]),
    "32": ("Ourense", ["OURENSE", "ORENSE"]),
    "33": ("Asturias", ["ASTURIAS", "OVIEDO"]),
    "34": ("Palencia", ["PALENCIA", "FALENCIA"]),
    "35": ("Las Palmas", ["LAS PALMAS"]),
    "36": ("Pontevedra", ["PONTEVEDRA"]),
    "37": ("Salamanca", ["SALAMANCA"]),
    "38": ("Santa Cruz de Tenerife", ["SANTA CRUZ DE TENERIFE"]),
    "39": ("Cantabria", ["CANTABRIA"]),
    "40": ("Segovia", ["SEGOVIA"]),
    "41": ("Sevilla", ["SEVILLA"]),
    "42": ("Soria", ["SORIA"]),
    "43": ("Tarragona", ["TARRAGONA"]),
    "44": ("Teruel", ["TERUEL"]),
    "45": ("Toledo", ["TOLEDO"]),
    "46": ("Valencia", ["VALENCIA"]),
    "47": ("Valladolid", ["VALLADOLID"]),
    "48": ("Bizkaia", ["VIZCAYA", "BIZKAIA"]),
    "49": ("Zamora", ["ZAMORA"]),
    "50": ("Zaragoza", ["ZARAGOZA"]),
    "51": ("Ceuta", ["CEUTA"]),
    "52": ("Melilla", ["MELILLA"]),
}

# Orden en que el BOE publica las provincias (por el nombre de la Junta), para recuperar una cabecera que el OCR perdió.
BOE_ORDER = ["01","02","03","04","33","05","06","07","08","09","10","11","39","12","13","14","15","16","17","18","19","20",
             "21","22","23","24","25","27","28","29","30","31","32","34","35","36","26","37","38","40","41","42","43","44","45",
             "46","47","48","49","50","51","52"]

# Circunscripciones del Senado que no son la provincia (una por isla).
ISLANDS = [
    ("mallorca", "Mallorca"),
    ("menorca", "Menorca"),
    ("ibiza", "Ibiza-Formentera"),
    ("formentera", "Ibiza-Formentera"),
    ("gran canaria", "Gran Canaria"),
    ("lanzarote", "Lanzarote"),
    ("fuerteventura", "Fuerteventura"),
    ("tenerife", "Tenerife"),
    ("la palma", "La Palma"),
    ("gomera", "La Gomera"),
    ("hierro", "El Hierro"),
]


def norm(text):
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c)).upper()
    return re.sub(r"[^A-Z0-9]+", " ", text).strip()


LOOKUP = {}
for _code, (_name, _aliases) in PROVINCES.items():
    for _alias in _aliases + [_name]:
        LOOKUP[norm(_alias)] = _code


def resolve_province(text, seen=()):
    for part in [text] + text.split("/"):
        key = norm(part)
        key = re.sub(r"^(?:JUNTA ELECTORAL (?:PROVINCIAL )?)?(?:(?:DE|DEL) )+", "", key)
        key = key if key in LOOKUP else re.sub(r"^(?:LA|LAS|LOS|EL)\s+", "", key)
        if key in LOOKUP:
            return LOOKUP[key]
        # Errores de OCR en una letra («Falencia», «Orense»…).
        close = difflib.get_close_matches(key, LOOKUP, n=4, cutoff=0.8) if len(key) >= 5 else []
        close = [c for c in close if LOOKUP[c] not in seen]
        if close:
            return LOOKUP[close[0]]
    return None


def island_of(text):
    key = norm(text)
    if not key or len(key) > 60:
        return None
    for needle, name in ISLANDS:
        if needle.upper() in key:
            return name
    return None


# Ruido de las cabeceras y pies de página del BOE.
DAYS = r"(?:Lunes|Martes|Mi[eé]rcoles|Jueves|Viernes|S[aá]bado|Domingo)"
MONTHS = r"(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)"
NOISE = [
    re.compile(r"^\d{2,6}$"),
    re.compile(rf"^{DAYS}(?:\s+\d{{1,2}})?\s*$", re.I),
    re.compile(rf"^(?:\d{{1,2}}\s+)?{MONTHS}\s+\d{{4}}$", re.I),
    re.compile(r"^(?:\d{1,2}\s+)?(?:" + MONTHS + r")\s+\d{4}.*(?:B\.?\s*O\.?\s*del\s*E|BOE)", re.I),
    re.compile(r"^(?:BOE|80E|B\.\s*O\.\s*del\s*E\.?)\b.*(?:n[uú]m|Núm)", re.I),
    re.compile(r"^(?:I{1,3}\.\s*)?Otras disposiciones$", re.I),
    re.compile(r"^JUNTAS ELECTORALES\s*PROVINCIALES$", re.I),
    re.compile(r"^\d{3,}\.$"),
    re.compile(r"^[_\s\d]+$"),
]


def is_noise(line):
    return any(p.match(line) for p in NOISE) or bool(
        re.match(rf"^(?:BOE núm\.\s*\d+)?[_\s]*{DAYS}\s+\d+\s+{MONTHS}\s+\d{{4}}", line, re.I)
    )


MARKER_ALONE = re.compile(r"^(?:(\d{1,2})|[IlJL!|])\s*[.:]?$")
MARKER_INLINE = re.compile(r"^(\d{1,2})\s*[.:]\s+(\S.*)$")
SUPLENTES = re.compile(r"^Suplentes?\s*[.:]?\s*(.*)$", re.I)
SUPLENTE_INLINE = re.compile(r"^Suplente\s*(?:(\d+))?\s*:\s*(\S.*)$", re.I)


def is_suplentes_word(text):
    """«Suplentes» o «Suplente», aun con errores de OCR (Sup/mItes, Suple7rús, SupIewte...)."""
    word = text.strip(" .:;")
    if not 4 <= len(word) <= 11 or not re.match(r"^[Ss][uUvV]", word):
        return False
    return max(difflib.SequenceMatcher(None, word.lower(), target).ratio() for target in ("suplentes", "suplente")) >= 0.7


def chamber_heading(line):
    """(cámara, resto) si la línea es «CONGRESO DE LOS DIPUTADOS» o «SENADO», aun con errores de OCR."""
    letters = re.sub(r"[^A-Z]", "", norm(line))
    if 15 <= len(letters) <= 30 and difflib.SequenceMatcher(None, letters[:22], "CONGRESODELOSDIPUTADOS").ratio() >= 0.8:
        return ("Congreso", "")
    first = line.split("(")[0].strip()
    if len(first) <= 9 and len(first) >= 5 and difflib.SequenceMatcher(None, norm(first), "SENADO").ratio() >= 0.7 and first.upper() == first:
        return ("Senado", line[len(first):])
    return None


def is_upper(text):
    letters = [c for c in text if c.isalpha()]
    if len(letters) < 3:
        return False
    return sum(c.isupper() for c in letters) / len(letters) >= 0.6


def join_wrapped(parts):
    """Une las líneas de un nombre partido por el fin de línea, sin dejar los guiones de separación."""
    out = ""
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if out.endswith(("-", "­")) and not out.endswith(" -"):
            out = out[:-1] + part
        else:
            out = f"{out} {part}".strip()
    return re.sub(r"\s+", " ", out)


UNREADABLE_PARTY = "Denominación ilegible en el BOE"


PARTY_WORDS = re.compile(
    r"\b(?:Partido|Partit|Coalici[oó]n|Coalici[oó]|Agrupaci[oó]n|Uni[oó]n|Uni[oó]|Unidad|Izquierda|Esquerra|Ezker|Bloque|Bloc|Frente|Front|Grupo|"
    r"Centro|Federaci[oó]n|Alianza|Movimiento|Moviment|Candidatura|Falange|Democracia|Convergència|Convergencia|Eusko|Euskal|Herri|"
    r"Los Verdes|Els Verds|Asamblea|Plataforma|Iniciativa|Verdes|Ecologistas|Humanista|Carlista|Comunista|Socialista|Liga|Fuerza|"
    r"Solidaridad|Acci[oó]n|Entesa|Compromis|Bildu|Nacionalista|Regionalista|Independiente|Independientes)\b|\([A-Z][A-Za-z0-9.\-/ ]{1,15}\)",
    re.I,
)


def clean_person(text):
    text = join_wrapped([text]).replace("­", "")
    text = text.rstrip(" .;,")
    match = re.search(r"\s*\(([^()]*)\)$", text)
    if match:
        inner = match.group(1)
        keep = re.search(r"[a-záéíóúñ]{3,}", inner) and not re.match(r"Ind", inner, re.I)
        if not keep:
            text = text[: match.start()].rstrip(" .;,")
    return text


def clean_party(parts):
    text = join_wrapped(parts).replace("­", "")
    return text.rstrip(" .;,")


def read_lines(pdf_paths):
    lines = []
    for path in pdf_paths:
        for page in fitz.open(path):
            for raw in page.get_text().splitlines():
                line = re.sub(r"[​-‏﻿]", "", raw).replace(" ", " ")
                line = re.sub(r"\s+", " ", line).strip()
                # Puntos o comillas sueltos delante de un número («.7. Nombre») son ruido del OCR.
                line = re.sub(r"^[.'’`¡·,;:\-–_ ]+(?=\d{1,2}\s*[.:])", "", line)
                if line and not is_noise(line):
                    lines.append(line)
    return lines


def parse(lines, seats=None):
    seats = seats or {}
    by_province = {code: [] for code in PROVINCES}
    problems = []
    province = None
    chamber = None
    constituency = ""
    current = None  # lista en curso
    mode = None  # 'header' | 'persons' | 'suplentes'
    last_person = None
    last_party_no = {}
    list_districts = False  # el distrito va dentro de cada lista (Senado de 1982 en Canarias)
    congress_seen = False  # la provincia en curso ya tuvo su título «CONGRESO»
    plain = False  # Senado de 1982 en Baleares: una línea por persona, «Nombre. Partido.»
    plain_buffer = []
    plain_groups = {}
    seen_provinces = set()
    cont_target = None  # el nombre al que se unen las líneas de continuación
    party_count = {}

    def flush():
        nonlocal current, mode, last_person, cont_target
        if current and province:
            by_province[province].append(current)
        current = None
        mode = None
        last_person = None
        cont_target = None

    def set_constituency(name):
        nonlocal constituency
        flush()
        constituency = name

    def start_party(number, first_text, keep_constituency=False):
        nonlocal current, mode, last_person, cont_target, constituency
        flush()
        if list_districts and number is not None and chamber == "Senado" and not keep_constituency:
            constituency = PROVINCES[province][0]
        key = (province, chamber, constituency)
        party_count[key] = party_count.get(key, 0) + 1
        order = number if number is not None else last_party_no.get(key, 0) + 1
        last_party_no[key] = order
        current = {
            "circunscripcion": constituency,
            "camara": chamber,
            "orden": order,
            "_party": [first_text] if first_text else [],
            "titulares": [],
            "suplentes": [],
        }
        mode = "header"
        last_person = None
        cont_target = None

    def add_person(number, text):
        # Varias personas en una sola línea («Nombre 3 Otro Nombre 4 Tercero»): el OCR perdió los puntos.
        pieces = re.split(r"\s+\d{1,2}[.,]?\s+(?=[A-ZÁÉÍÓÚÑ][a-záéíóúñ])", text)
        if len(pieces) > 1:
            for k, piece in enumerate(pieces):
                add_person_one(number + k, clean_person(piece))
            return
        add_person_one(number, text)

    def add_person_one(number, text):
        nonlocal last_person, mode, cont_target
        if mode == "header":
            mode = "persons"
        person = {"numero": number, "nombre": text}
        if mode == "suplentes":
            current["suplentes"].append(person)
            last_person = cont_target = person
        else:
            if chamber == "Senado":
                person["suplentes"] = []
            current["titulares"].append(person)
            last_person = cont_target = person

    def flush_plain_paragraph():
        nonlocal plain_buffer
        text = join_wrapped(plain_buffer).replace("­", "")
        plain_buffer = []
        if not text:
            return
        name, _, party = text.partition(". ")
        if not party:
            name, party = text.rstrip("."), UNREADABLE_PARTY
        group = plain_groups.setdefault((province, constituency), {})
        group.setdefault(party.rstrip(" ."), []).append(name.strip())

    def flush_plain():
        nonlocal plain_buffer
        if plain_buffer:
            flush_plain_paragraph()
        for (code, circ), parties in list(plain_groups.items()):
            if code != province:
                continue
            for order, (party, names) in enumerate(parties.items(), 1):
                by_province[code].append({
                    "circunscripcion": circ,
                    "camara": "Senado",
                    "orden": order,
                    "_party": [party],
                    "titulares": [{"numero": n, "nombre": clean_person(name), "suplentes": []} for n, name in enumerate(names, 1)],
                    "suplentes": [],
                })
            del plain_groups[(code, circ)]

    i = 0
    while i < len(lines):
        line = lines[i]
        nxt = lines[i + 1] if i + 1 < len(lines) else ""

        # Provincia.
        match = re.match(r"^J[a-z]{2,4} Electora.(?:\s+(?:Provincial\s+)?(?:de(?:l)?|\w{2,3})(?:\s+(.+))?)?\s*$", line, re.I)
        if match:
            head = match.group(1) or ""
            code = resolve_province(head, seen_provinces) if head else None
            used = 1
            if not code and not head.endswith("/"):
                code = resolve_province(f"{head} {nxt}".strip(), seen_provinces)
                used = 2
            if code:
                flush()
                flush_plain()
                plain = False
                list_districts = False
                congress_seen = False
                seen_provinces.add(code)
                province, chamber = code, None
                constituency = PROVINCES[code][0]
                i += used
                continue

        if not province:
            i += 1
            continue

        # Después de la última provincia el PDF sigue con otras disposiciones del mismo número del BOE.
        if re.match(r"^(?:BANCO DE ESPA|Cambios oficiales|ADMINISTRACI[OÓ]N DE JUSTICIA|COMUNIDAD AUT)", line):
            break

        # Cámara.
        match = chamber_heading(line)
        if match and match[0] == "Congreso" and congress_seen and province in BOE_ORDER:
            # Otro «CONGRESO» tras un Senado: falta la cabecera de la provincia siguiente.
            later = [c for c in BOE_ORDER[BOE_ORDER.index(province) + 1:] if c not in seen_provinces]
            if later:
                flush()
                flush_plain()
                plain = False
                list_districts = False
                congress_seen = False
                province = later[0]
                seen_provinces.add(province)
                problems.append(f"{PROVINCES[province][0]}: cabecera de la Junta no legible, deducida por el orden del BOE")
        if match:
            flush()
            flush_plain()
            plain = False
            congress_seen = congress_seen or match[0] == "Congreso"
            chamber = match[0]
            constituency = PROVINCES[province][0]
            isle = island_of(match[1]) if match[1] else None
            if isle:
                constituency = isle
            i += 1
            continue

        # «(Distrito de Mallorca)» (1982): dentro de una lista cambia su circunscripción; fuera, empieza un bloque
        # de personas con el partido detrás del nombre.
        if chamber == "Senado":
            district = re.match(r"^\(?\s*Distrito(?:\s+electoral)?(?:\s+de)?\s+(.+?)\s*\)?\s*:?$", line, re.I)
            if district and island_of(district.group(1)):
                isle = island_of(district.group(1))
                if current is not None:
                    list_districts = True
                    if mode == "header" and not current["titulares"]:
                        current["circunscripcion"] = isle
                    else:
                        # Misma lista en otra isla: una candidatura por isla, con el mismo partido.
                        saved = current
                        flush()
                        constituency = isle
                        start_party(saved["orden"], None, keep_constituency=True)
                        current["_party"] = list(saved["_party"])
                else:
                    flush_plain()
                    set_constituency(isle)
                    plain = True
                i += 1
                continue
            if plain:
                if re.match(r"^\d{1,2}\s*[.:]", line) or re.match(r"^SENADO", line):
                    flush_plain()
                    plain = False
                else:
                    plain_buffer.append(line)
                    if re.sub(r"[­\s]+$", "", line).endswith("."):
                        flush_plain_paragraph()
                    i += 1
                    continue

        # Circunscripciones del Senado (islas).
        if chamber == "Senado":
            heading = re.match(
                r"^(?:\(?\s*(?:Circunscripci[oó]n(?:\s+electoral)?|Distrito)\s*:?\s*(?:de\s+)?)?([^()\d]*?)\s*\)?\.?$",
                line,
                re.I,
            )
            prefix = re.match(r"^\(?\s*(?:Circunscripci[oó]n|Distrito)", line, re.I)
            bare = re.fullmatch(
                r"(?:Gran Canaria|Lanzarote|Fuerteventura|Mallorca|Menorca|Ibiza[- ]Formentera|Tenerife|La Palma|La Gomera|El Hierro)\.?",
                line,
                re.I,
            )
            if (prefix or bare) and heading:
                text = heading.group(1)
                if prefix and not island_of(text) and nxt and not MARKER_ALONE.match(nxt):
                    text = f"{text} {nxt}"
                    i += 1
                isle = island_of(text)
                if isle:
                    set_constituency(isle)
                    i += 1
                    continue
                if prefix:
                    problems.append(f"{PROVINCES[province][0]}: circunscripción no reconocida «{line}»")

        if not chamber:
            # Algunas provincias de 1982 no llevan el título «CONGRESO DE LOS DIPUTADOS»: la primera lista es la suya.
            if MARKER_INLINE.match(line) or MARKER_ALONE.match(line):
                chamber = "Congreso"
                constituency = PROVINCES[province][0]
            else:
                i += 1
                continue

        # Suplentes: «Suplentes», «Suplente.» o «Suplente: Nombre».
        match = SUPLENTE_INLINE.match(line)
        if match and current:
            number = int(match.group(1)) if match.group(1) else None
            text = clean_person(match.group(2))
            if mode == "persons" and last_person is not None and chamber == "Senado":
                subs = last_person.setdefault("suplentes", [])
                cont_target = {"numero": number or len(subs) + 1, "nombre": text}
                subs.append(cont_target)
            else:
                cont_target = {"numero": number or len(current["suplentes"]) + 1, "nombre": text}
                current["suplentes"].append(cont_target)
            i += 1
            continue
        match = SUPLENTES.match(line)
        if current and ((match and not re.search(r"[A-Za-zÁ-ú]{2}", match.group(1))) or is_suplentes_word(line)):
            mode = "suplentes"
            last_person = None
            i += 1
            continue

        # Marcadores de número, solos o con el texto en la misma línea.
        marker = MARKER_ALONE.match(line)
        number = None
        text = None
        consumed = 1
        if marker:
            number = int(marker.group(1)) if marker.group(1) else 1
            if nxt and not MARKER_ALONE.match(nxt) and not is_noise(nxt):
                text, consumed = nxt, 2
        else:
            marker = MARKER_INLINE.match(line)
            if marker:
                number, text = int(marker.group(1)), marker.group(2)
            else:
                # «I. Nombre Apellido»: el OCR lee el 1 como letra. Con mayúsculas es parte de un nombre de partido.
                letter = re.match(r"^[Il!|]\s*[.:]\s+(\S.*)$", line)
                if letter and not is_upper(letter.group(1)) and mode in ("header", "persons"):
                    number, text = 1, letter.group(1)
                else:
                    # «1 José Pérez»: el OCR pierde el punto del número.
                    nodot = re.match(r"^(\d{1,2})\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+ .*)$", line)
                    if nodot and mode in ("header", "persons") and not is_upper(nodot.group(2)):
                        number, text = int(nodot.group(1)), nodot.group(2)

        if number is not None and text is not None:
            # Si la línea siguiente quedó vacía por el ruido, el texto puede ser un título de cámara: no es un marcador.
            if re.match(r"^(CONGRESO DE LOS DIPUTADOS|SENADO)\b", text):
                i += 1
                continue
            party_like = is_upper(text)
            if current is not None and mode in ("persons", "suplentes"):
                expected_person = len(current["suplentes"] if mode == "suplentes" else current["titulares"]) + 1
                expected_party = last_party_no.get((province, chamber, constituency), 0) + 1
                if number == expected_party and number != expected_person:
                    party_like = is_upper(text) or bool(PARTY_WORDS.search(text))
                elif number == expected_person and number != expected_party:
                    party_like = is_upper(text)
            elif current is None:
                party_like = True
            restart = (
                not party_like
                and current is not None
                and mode == "persons"
                and number == 1
                and len(current["titulares"]) >= 2
                and not chamber_heading(text)
            )
            if restart and chamber == "Congreso" and last_party_no.get((province, chamber, constituency), 0) >= 3:
                # ¿Cuántas personas seguidas vienen numeradas 1, 2, 3...? Una lista del Senado lleva como mucho tres.
                run, k = 0, i
                while k < len(lines):
                    nxt_line = lines[k]
                    hit = MARKER_ALONE.match(nxt_line) or MARKER_INLINE.match(nxt_line)
                    if not hit or (hit.group(1) and int(hit.group(1)) != run + 1) and not MARKER_ALONE.match(nxt_line):
                        break
                    run += 1
                    k += 2 if MARKER_ALONE.match(nxt_line) else 1
                    if run > 4:
                        break
                if run <= 3 and seats.get(province, 0) >= 5:
                    flush()
                    chamber = "Senado"
                    constituency = PROVINCES[province][0]
                    problems.append(f"{PROVINCES[province][0]}: falta el título «SENADO», deducido por la numeración")
                    start_party(None, UNREADABLE_PARTY)
                    mode = "header"
                    party_like = False
                    restart = False
            if restart:
                # La numeración vuelve a 1: falta la cabecera de la lista siguiente en el texto del BOE.
                start_party(None, UNREADABLE_PARTY)
                problems.append(f"{PROVINCES[province][0]} ({chamber}): lista sin denominación legible")
                mode = "header"
                party_like = False
            if party_like:
                start_party(number, text)
            elif current:
                words = text.rstrip(" .").rsplit(" ", 1)
                glued = len(words) == 2 and is_suplentes_word(words[1]) and mode == "persons"
                add_person(number, clean_person(words[0] if glued else text))
                if glued:
                    mode = "suplentes"
            i += consumed
            continue

        # Un nombre de partido en mayúsculas sin su número (el OCR lo pierde a veces) abre una lista nueva.
        if current is not None and mode in ("persons", "suplentes") and is_upper(line) and len(line.split()) >= 2:
            prefixed = re.match(r"^(\d{1,2})\s+(\D.*)$", line)
            start_party(int(prefixed.group(1)) if prefixed else None, prefixed.group(2) if prefixed else line)
            i += 1
            continue

        # Cabecera ya completa (acaba en «(SIGLAS)») y una línea con aspecto de nombre: es la primera persona,
        # a la que el OCR le perdió el número.
        if (
            current is not None
            and mode == "header"
            and re.search(r"\)\.?$", " ".join(current["_party"]).strip())
            and not is_upper(line)
            and not PARTY_WORDS.search(line)
            and re.match(r"^[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?: [A-Za-záéíóúñÁÉÍÓÚÑ.'\-]+){1,6}\.?$", line)
        ):
            add_person(1, clean_person(line))
            i += 1
            continue

        # Línea de continuación.
        if current is not None:
            if mode == "header":
                current["_party"].append(line)
            elif cont_target is not None:
                cont_target["nombre"] = clean_person(join_wrapped([cont_target["nombre"], line]))
        i += 1
    flush()
    flush_plain()

    # Listas sin titulares: el OCR perdió el número de la primera persona y su nombre quedó en la cabecera.
    for candidacies in by_province.values():
        for candidacy in candidacies:
            if candidacy["titulares"] or not candidacy["_party"]:
                continue
            parts = candidacy["_party"]
            cut = next((k for k, part in enumerate(parts) if not is_upper(part) and not PARTY_WORDS.search(part)), None)
            if cut is None:
                continue
            names = [clean_person(re.sub(r"^\W*\d{0,2}\W+(?=[A-ZÁÉÍÓÚÑ])", "", part)) for part in parts[cut:]]
            candidacy["_party"] = parts[:cut] or [UNREADABLE_PARTY]
            candidacy["titulares"] = [
                {"numero": n, "nombre": name, **({"suplentes": []} if candidacy["camara"] == "Senado" else {})}
                for n, name in enumerate(names, 1)
                if name
            ]

    for code, candidacies in by_province.items():
        last = {}
        for candidacy in candidacies:
            group = (candidacy["camara"], candidacy["circunscripcion"] if code not in ("07", "35", "38") else candidacy["camara"])
            # El número de lista que el OCR leyó mal (0, 11 por 1l...) se rehace con el orden del texto.
            text = " ".join(candidacy["_party"])
            previous = last.get(group, (0, ""))
            if candidacy["orden"] <= 0 or candidacy["orden"] < previous[0]:
                candidacy["orden"] = previous[0] if text == previous[1] else previous[0] + 1
            last[group] = (candidacy["orden"], text)
        for candidacy in candidacies:
            candidacy["partido"] = clean_party(candidacy.pop("_party")) or UNREADABLE_PARTY
            candidacy["partido"] = re.sub(r"^\d{1,2}\s+(?=\D)", "", candidacy["partido"])
            # Las personas de una lista van numeradas 1, 2, 3...: un número distinto es un error de lectura.
            for people in (candidacy["titulares"], candidacy["suplentes"]):
                for index, person in enumerate(people, 1):
                    person["numero"] = index
                    for sub in person.get("suplentes", []):
                        sub["numero"] = person["suplentes"].index(sub) + 1
    return by_province, problems


def congress_seats(year):
    """Escaños por provincia de la elección (src/data/<año>/generales/resultados.ts)."""
    path = ROOT / "src" / "data" / year / "generales" / "resultados.ts"
    match = re.search(r"export const constituencySeats[^=]*= (\{.*?\});", path.read_text(encoding="utf-8")) if path.exists() else None
    return json.loads(match.group(1)) if match else {}


def split_party_tail(name):
    """Separa el partido de los nombres de personas que el OCR dejó pegados detrás de las siglas."""
    match = re.match(r"^(.*?\([^()]{2,25}\))[\s.]*(.*)$", name)
    if not match or not match.group(2):
        return name, []
    head, tail = match.group(1), match.group(2)
    tail = re.sub(r"^(?:[1Il!|]\.?|lo|\.l\.|\W+)\s*(?=[A-ZÁÉÍÓÚÑ])", "", tail)
    if re.fullmatch(r"[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?: [A-Za-zÁÉÍÓÚÑáéíóúñ.'\-]+){1,6}\.?", tail):
        return head, [clean_person(tail)]
    people = [clean_person(part) for part in re.split(r"(?<=\))\.\s+", tail) if part.strip()]
    if len(people) >= 2 and all(re.match(r"^[A-ZÁÉÍÓÚÑ]", part) for part in people):
        return head, people
    return name, []


def repair_party_names(by_province, year):
    """Cambia una denominación con errores de OCR (aparece una sola vez) por la de otra elección que casi coincide."""
    trusted = {}
    for path in (ROOT / "public").glob("*/generales/datos-electorales/candidaturas.json"):
        if path.parts[-4] == year and "repeticiones" not in path.parts:
            continue
        for province in json.loads(path.read_text(encoding="utf-8"))["provincias"]:
            for candidacy in province["candidaturas"]:
                trusted.setdefault(norm(candidacy["partido"]), candidacy["partido"])
    counts = {}
    for candidacies in by_province.values():
        for candidacy in candidacies:
            counts[candidacy["partido"]] = counts.get(candidacy["partido"], 0) + 1
    for name, count in counts.items():
        if count >= 3:
            trusted.setdefault(norm(name), name)
    keys = list(trusted)
    cache = {}
    changed = 0
    for candidacies in by_province.values():
        for candidacy in candidacies:
            name = candidacy["partido"]
            if counts[name] >= 3 or name == UNREADABLE_PARTY or len(name) < 12:
                continue
            key = norm(name)
            if key in trusted:
                continue
            if key not in cache:
                close = difflib.get_close_matches(key, keys, n=1, cutoff=0.9)
                cache[key] = trusted[close[0]] if close else None
            if cache[key]:
                candidacy["partido"] = cache[key]
                changed += 1
    return changed


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    year = sys.argv[1]
    lines = read_lines(sys.argv[2:])
    by_province, problems = parse(lines, congress_seats(year))
    split = 0
    for candidacies in by_province.values():
        for candidacy in candidacies:
            head, people = split_party_tail(candidacy["partido"])
            if people:
                candidacy["partido"] = head
                extra = [
                    {"numero": 0, "nombre": name, **({"suplentes": []} if candidacy["camara"] == "Senado" else {})}
                    for name in people
                ]
                candidacy["titulares"] = extra + candidacy["titulares"] if len(extra) < 3 else extra or candidacy["titulares"]
                for index, person in enumerate(candidacy["titulares"], 1):
                    person["numero"] = index
                split += 1
    if split:
        print(f"  {split} denominaciones con nombres de personas pegados: separados")
    repaired = repair_party_names(by_province, year)
    if repaired:
        print(f"  {repaired} denominaciones de partido corregidas por parecido con las de otras elecciones")
    # Un bloque de suplentes sin su título «Suplentes» se lee como una lista nueva sin partido, y la lista que
    # viene después repite su número. Ese bloque es de la lista anterior: se le pasa como suplentes.
    orphans = 0
    for code, candidacies in by_province.items():
        for chamber in ("Congreso", "Senado"):
            group = [c for c in candidacies if c["camara"] == chamber]
            for k in range(1, len(group)):
                block, previous = group[k], group[k - 1]
                following = group[k + 1] if k + 1 < len(group) else None
                want = congress_seats(year).get(code)
                if chamber == "Congreso":
                    # Una lista del Congreso lleva tantos titulares como escaños: un bloque más corto es de suplentes.
                    fits = bool(want) and len(previous["titulares"]) == want and len(block["titulares"]) < want
                else:
                    fits = False  # En el Senado los suplentes de 1982 y 1986 van dentro de cada titular: solo se une si repite número.
                repeated = following is not None and following["orden"] == block["orden"] and previous["orden"] < block["orden"]
                if (
                    block["partido"] == UNREADABLE_PARTY
                    and not previous["suplentes"]
                    and len(block["titulares"]) <= 4
                    and (fits or repeated)
                ):
                    previous["suplentes"] = [
                        {"numero": i, "nombre": person["nombre"]} for i, person in enumerate(block["titulares"], 1)
                    ]
                    candidacies.remove(block)
                    orphans += 1
    if orphans:
        print(f"  {orphans} bloques de suplentes sin título: pasan a la lista anterior")
    # Si el OCR leyó mal el número de una lista (un 6 por un 8) hay dos listas con el mismo número. Las listas van
    # en el orden del BOE, así que se numeran de nuevo en ese orden. Las islas (Canarias, Baleares) numeran aparte.
    renumbered = 0
    for code, candidacies in by_province.items():
        if code in ("07", "35", "38"):
            continue
        for chamber in ("Congreso", "Senado"):
            group = [c for c in candidacies if c["camara"] == chamber]
            if len({c["orden"] for c in group}) != len(group):
                for position, candidacy in enumerate(group, 1):
                    candidacy["orden"] = position
                renumbered += 1
    if renumbered:
        print(f"  {renumbered} provincias con números de lista repetidos: renumeradas en el orden del BOE")
    seats = congress_seats(year)
    moved = 0
    for code, candidacies in by_province.items():
        for candidacy in candidacies:
            want = seats.get(code)
            extra = len(candidacy["titulares"]) - want if want else 0
            # Una lista del Congreso lleva tantos titulares como escaños: los que sobran, con la numeración
            # seguida, son los suplentes a los que el OCR les perdió el título «Suplentes».
            if candidacy["camara"] == "Congreso" and 0 < extra <= 10 and not candidacy["suplentes"]:
                candidacy["suplentes"] = candidacy["titulares"][want:]
                candidacy["titulares"] = candidacy["titulares"][:want]
                for index, person in enumerate(candidacy["suplentes"], 1):
                    person["numero"] = index
                moved += 1
    if moved:
        print(f"  {moved} listas con suplentes sin título: los titulares que pasan de los escaños se mueven a suplentes")
    output = {
        "provincias": [
            {"codigo": code, "nombre": PROVINCES[code][0], "candidaturas": by_province[code]}
            for code in sorted(PROVINCES)
        ]
    }
    out_path = ROOT / "public" / year / "generales" / "datos-electorales" / "candidaturas.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(output, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    total = sum(len(v) for v in by_province.values())
    empty = [PROVINCES[c][0] for c, v in by_province.items() if not v]
    print(f"{year}: {total} candidaturas; provincias vacías: {empty or 'ninguna'}")
    for problem in problems:
        print("  AVISO", problem)


if __name__ == "__main__":
    main()
