"""Extrae el programa electoral del PCE (15 de junio de 1977) al esquema compartido.

El PDF oficial digitalizado (5 páginas, sin capa de texto) procede del Archivo de la Transición
(aprobado en el Pleno Ampliado del Comité Central del PCE, 14-15 de abril de 1977, Madrid).
Las páginas 2 a 4 son pliegos horizontales a cuatro columnas y la página 5 tiene dos columnas.
La extracción lee el OCR de Windows en `.cache/1977-pce/ocr/p*.json` en orden de lectura.

Uso:
  python scripts/extract_pce_1977.py [pdf] [out] [--depurar <archivo>]
"""
from __future__ import annotations

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import argparse
import json
import re
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_2023_common import (  # noqa: E402
    CATEGORY_PATTERNS,
    EXTRA_COLECTIVOS,
    EXTRA_PALANCAS,
    EXTRA_TERRITORIOS,
    make_sentence_case,
    make_short_title,
)

ROOT = Path(__file__).resolve().parents[5]
DEFAULT_PDF = ROOT / 'public/1977/generales/programas/pce-programa-15j-1977.pdf'
DEFAULT_OUT = ROOT / 'src/data/1977/generales/programas/pce.json'
OCR_DIR = ROOT / '.cache/1977-pce/ocr'
SOURCE_URL = 'https://webpte.s3.eu-west-3.amazonaws.com/Documentos/PCE/Programa+electoral+del+PCE+1977.pdf'

# Banner headers printed at the top/bottom of the leaflet spreads (not body text).
NOISE_LINES = {
    'VOTAR COMUNISTA li',
    'PROGRAMA ELECTORAL',
    'PARTIDO COMUNISTA DE ESPAÑA',
    'PARTIDO COMUNISTA',
    'DE ESPAÑA',
    'EL VOTO COMUNISTA ES',
    'UN VOTO POR LA DEMOCRACIA',
    'MEDIDAS SOCIALES',
    'PARA EL CAMPO',
    'POR UN CODIGO DE DERECHOS',
    'DE LOS TRABAJADORES',
    'TRANSFORMACION DEMOCRATICA',
    'DE LA ENSEÑANZA',
    'IGUALDAD',
    'DE LA MUJER',
    '4.',
    '9.',
}

# Targeted OCR normalization fixes for italic 1977 print scanned via Windows OCR.
OCR_FIXES = [
    (r'\be/\s*', 'el '),
    (r'\beI\b', 'el'),
    (r'\bE/\s*', 'El '),
    (r'\bEI\b', 'El'),
    (r'\bF/\s*PCE\b', 'El PCE'),
    (r'\bH PCE\b', 'El PCE'),
    (r'\bef\b', 'el'),
    (r'\bfos\b', 'los'),
    (r'\btos\b', 'los'),
    (r'\b105\b', 'los'),
    (r'\biOS\b', 'los'),
    (r'\bIOS\b', 'los'),
    (r'\bJos\b', 'los'),
    (r'\bVos\b', 'los'),
    (r'\bios\b', 'los'),
    (r'[\[\{]os\b', 'los'),
    (r"(?<!\w)'os\b", 'los'),
    (r'(?<!\w)/os\b', 'los'),
    (r'\bfa\b', 'la'),
    (r'\bJa\b', 'la'),
    (r'\bia\b', 'la'),
    (r'(?<!\w)[/\{\[\(]a\b', 'la'),
    (r'\bta\b', 'la'),
    (r"(?<!\w)'a\b", 'la'),
    (r'\bfas\b', 'las'),
    (r'\btas\b', 'las'),
    (r'(?<!\w)/a5\b', 'las'),
    (r'\bde/(?!\w)', 'del'),
    (r'\bdef\b', 'del'),
    (r'\bdei\b', 'del'),
    (r'\ba/(?!\w)', 'al'),
    (r'\bfo\b', 'lo'),
    (r'\b10\b', 'lo'),
    (r'(?<!\w)/o\b', 'lo'),
    (r'\bV\b', 'y'),
    (r"\bY'\b", 'y'),
    (r'\bv\b', 'y'),
    (r'\bu las\b', 'a las'),
    (r'\bpa/s\b', 'país'),
    (r'([A-Za-zÁÉÍÓÚáéíóúñÑ])/(?!\w)', r'\1l'),
    (r'([A-Za-zÁÉÍÓÚáéíóúñÑ])/([A-Za-zÁÉÍÓÚáéíóúñÑ])', r'\1l\2'),
    (r'\bfe vofuntad\b', 'la voluntad'),
    (r'\bsala rios\b', 'salarios'),
    (r'\bgenera-\s*/ización\b', 'generalización'),
    (r'\bmediaempresa\b', 'mediana empresa'),
    (r'\bproporCionãrá\b', 'proporcionará'),
    (r'\bcon tro/\b', 'control'),
    (r'\bcon trol\b', 'control'),
    (r'\bprofe, sores\b', 'profesores'),
    (r'\bparOcularmente\b', 'particularmente'),
    (r'\blabora"', 'laborará'),
    (r'\bel /o\b', 'ello'),
    (r'\bel lo\b', 'ello'),
    (r'\bserviCio\b', 'al servicio'),
    (r'\brepresentadosg;', 'representados'),
    (r'\b\'Vacional\b', 'Nacional'),
    (r'\bexteriore\b', 'exterior,'),
    (r'\botta[s]?\b', 'otras'),
    (r'\beconoe/', 'economía, el '),
    (r'\beconoel\b', 'economía, el'),
    (r'\[aborales\b', 'laborales'),
    (r'\btecnologla\b', 'tecnología'),
    (r"\bpai'", 'país,'),
    (r'\bdentro\?', 'dentro'),
    (r'\blos Municipios lo de\b', 'los Municipios (o de'),
    (r'\bnacionalida\.\s*des\b', 'nacionalidades'),
    (r'\bDeberé\b', 'Deberá'),
    (r'\bpolitica\b', 'política'),
    (r'\bpoliticos\b', 'políticos'),
    (r'\bpolitico\b', 'político'),
    (r'\bpodria\b', 'podría'),
    (r'\basi\b', 'así'),
    (r'\bagricolas\b', 'agrícolas'),
    (r'\bagricolas\b', 'agrícolas'),
    (r'\bjuridicos\b', 'jurídicos'),
    (r'\bcientifica\b', 'científica'),
    (r'\b0 potenciarán\b', 'o potenciarán'),
    (r'\b0\b', 'o'),
    (r'\blegar\b', 'llegar'),
    (r'\bSA\b', 'su'),
    (r'\bsa adopción\b', 'su adopción'),
    (r'\bFunción\b', 'función'),
    (r'\bFamiliar\b', 'familiar'),
    (r'\bIgual\b', 'igual'),
    (r'\bCon los\b', 'con los'),
    (r'\bY defensa\b', 'y defensa'),
    (r'\bSENPA>\s*/RYDA\b', 'SENPA, IRYDA'),
    (r'\bSENPA>\s*lRYDA\b', 'SENPA, IRYDA'),
    (r'\bFondos\b', 'fondos'),
    (r'\betC;', 'etc.;'),
    (r'\bala\b', 'a la'),
    (r'\bequipa\.\s*mientos\b', 'equipamientos'),
    (r'insuficientes,\'', 'insuficientes;'),
    (r',$', '.'),
    (r'\bcorno\b', 'como'),
    (r'\belfo\b', 'ello'),
    (r'\belfos\b', 'ellos'),
    (r'\beflor\b', 'ello,'),
    (r'\bElfo\b', 'Ello'),
    (r'\binconme\b', 'incólume'),
    (r'\bGõbierno\b', 'Gobierno'),
    (r'\b/ibresw\b', 'libres.'),
    (r'\brodos\b', 'todos'),
    (r'\blospresospolíticos\b', 'los presos políticos'),
    (r'\blibertada\b', 'libertad a'),
    (r'\bpo//ticos\b', 'políticos'),
    (r'\bpol/ticos\b', 'políticos'),
    (r'\bpoliticast\b', 'políticas,'),
    (r'\bcontri-?boye\b', 'contribuye'),
    (r'\bven, cidos\b', 'vencidos'),
    (r'\bquejuegan\b', 'que juegan'),
    (r'\bOttos\b', 'otros'),
    (r'\bpopu/an\b', 'popular.'),
    (r'\bsinnúmero\b', 'sinnúmero'),
    (r'\bplena•\s*rnente\b', 'plenamente'),
    (r'\bse propo•\s*ne\b', 'se propone'),
    (r'\b18 democracia\b', 'la democracia'),
    (r'\bindo-?pendientemente\b', 'independientemente'),
    (r'"oles en el\b', 'ñoles en el futuro.'),
    (r'\bsegundó\b', 'segundo'),
    (r'\be/ecroral\b', 'electoral'),
    (r'\bc larificar\b', 'clarificar'),
    (r'\bceremoniB\b', 'ceremonia'),
    (r'\bdela\b', 'de la'),
    (r'\bnadiese\b', 'nadie se'),
    (r'\binvocarla\b', 'invocar la'),
    (r'\bnegare/\b', 'negar el'),
    (r'\bsala comunistas\b', 'sal a comunistas'),
    (r'\bnacionGhstas\b', 'nacionalistas'),
    (r'\bdemo»\s*crético\b', 'democrático'),
    (r'\bhechoS#\b', 'hechos.'),
    (r'\binequivocoe\b', 'inequívoco.'),
    (r'\btarge\b', 'larga'),
    (r'\bmNes\b', 'miles'),
    (r'\belAtoto\b', 'el voto'),
    (r'\bgarantla\b', 'garantía'),
    (r'\b/ucha\b', 'lucha'),
    (r'\be4Bbote\b', 'elabore'),
    (r'\báquierda\b', 'izquierda'),
    (r'\bpfeno\b', 'pleno'),
    (r'\bmem\s*dios\b', 'medios'),
    (r'\bmujeri\b', 'mujer.'),
    (r'\bióvenes\b', 'jóvenes'),
    (r'\btegiones\b', 'regiones'),
    (r'\bmu\.\s*nicipal\b', 'municipal'),
    (r'\bfuntad\b', 'luntad'),
    (r'\bcoopera\.\s*ción\b', 'cooperación'),
    (r'\bpa/ses\b', 'países'),
    (r'\bmTnimo\b', 'mínimo'),
    (r'\bespecifid9d\b', 'especificidad'),
    (r'\bpofitiéa\b', 'política'),
    (r'\bdesarropo\b', 'desarrollo'),
    (r'\bprimee\b', 'primer'),
    (r'\beconó•\s*mico\b', 'económico'),
    (r'\bAf referirnos\b', 'Al referirnos'),
    (r'\b/g confianza\b', 'la confianza'),
    (r'\bobrem\s*rose\b', 'obreros,'),
    (r'\bagricu/-?tores\b', 'agricultores'),
    (r'\bsoci&\s*les\b', 'sociales'),
    (r'\bdtga-?nos\b', 'órganos'),
    (r'\bihora\b', 'ahora'),
    (r'\bpes-?cadoces\b', 'pescadores'),
    (r'\bespab\s*da\b', 'espalda'),
    (r'\bpollticos\b', 'políticos'),
    (r'\bropa/espolfticos\b', 'ropajes políticos'),
    (r'\bganadet/a\b', 'ganadería'),
    (r'\btea/\b', 'real'),
    (r'\bcoyun-?rurales\b', 'coyunturales'),
    (r'\bflama\b', 'llama'),
    (r'\bestabiliza-?ciÔn\b', 'estabilización'),
    (r'\bpona\b', 'por la'),
    (r'\btnayor\b', 'mayor'),
    (r'\btentas\b', 'rentas'),
    (r'\bPCEe\b', 'PCE,'),
    (r'\bracionalmen te\b', 'racionalmente'),
    (r'\be/pa/s\b', 'el país'),
    (r'\bcontribuirla\b', 'contribuiría'),
    (r'\breducirla\b', 'reducir la'),
    (r'\bsa/a•\s*rios\b', 'salarios'),
    (r'\b/ización\b', 'lización'),
    (r'\bdesamo//o\b', 'desarrollo'),
    (r'\baprovecharniento\b', 'aprovechamiento'),
    (r'\bona baja\b', 'una baja'),
    (r'\bdesarro/fo\b', 'desarrollo'),
    (r'\bpro•\s*pias\b', 'propias'),
    (r'\b13 pequeña\b', 'la pequeña'),
    (r'\btendrja\b', 'tendría'),
    (r'\bprogre\.\s*sivamente\b', 'progresivamente'),
    (r'\bseña preciso\b', 'sería preciso'),
    (r'\befi\.\s*cazmente\b', 'eficazmente'),
    (r'\bfacNi-?tar\b', 'facilitar'),
    (r'\bI -s \'ituto\b', 'Instituto'),
    (r'\b\'Vacional\b', 'Nacional'),
    (r'\bcarecela\b', 'carece la'),
    (r'\be/e•\s*menta/\b', 'elemental'),
    (r'\bhãbr/a\b', 'habría'),
    (r'\b/RYDA\b', 'IRYDA'),
    (r'\bproa\s*ductor\b', 'productor'),
    (r'\bfiea/izar\b', 'Realizar'),
    (r'\bredi5-?tribuya\b', 'redistribuya'),
    (r'\bfatifun-?distas\b', 'latifundistas'),
    (r'\breacionales\b', 'racionales'),
    (r'\bfarndiares\b', 'familiares'),
    (r'\bsolicitem\b', 'soliciten.'),
    (r'\bpto-?ductos\b', 'productos'),
    (r'\bcuatesquiera\b', 'cualesquiera'),
    (r'\bganadeña\b', 'ganadería'),
    (r'\bPótenciarel\b', 'Potenciar el'),
    (r'\bswa\b', 'sirva'),
    (r'\bruta/ eo\b', 'rural en'),
    (r'\bdefenso\b', 'defensa'),
    (r'\bpesque\.\s*ro\b', 'pesquera'),
    (r'\btransformadoram\b', 'transformadora.'),
    (r'\be\' empleo\b', 'el empleo'),
    (r'\b\[aborales\b', 'laborales'),
    (r'\bplanifica•\s*ciónv ana\b', 'planificación, una'),
    (r'\bhabrla\b', 'habría'),
    (r'\bsintetizarlas\b', 'sintetizar las'),
    (r'\brepresentadosg;\b', 'representados'),
    (r'\bper•\s*sonalidades\b', 'personalidades'),
    (r'\bDeberlan\b', 'Deberían'),
    (r'\bypara\b', 'y para'),
    (r'\bde-?tnoctatización\b', 'democratización'),
    (r'\bCionãrá\b', 'cionará'),
    (r'\bVFP\b', 'y FP'),
    (r'\brea/mente\b', 'realmente'),
    (r'\bcon•\s*tro/\b', 'control'),
    (r'\bautonomja\b', 'autonomía'),
    (r'\btecnolog/a\b', 'tecnología'),
    (r'\birwestigación\b', 'investigación'),
    (r'\bpai\'\b', 'país,'),
    (r'\bmaseose\b', 'museos,'),
    (r'\bredama\b', 'reclama'),
    (r'\btodavla\b', 'todavía'),
    (r'\bcreac/dn\b', 'creación'),
    (r'\bexpre-?si6n\b', 'expresión'),
    (r'\bpre-?gentiva\b', 'preventiva'),
    (r'\bintegra&nente\b', 'integralmente'),
    (r'\bdentro\?\b', 'dentro'),
    (r'\bSeguri•\s*dad\b', 'Seguridad'),
    (r'\bdesarro/ie\b', 'desarrolle'),
    (r'\bequipa\.\s*mientos\b', 'equipamientos'),
    (r'\bgue\b', 'que'),
    (r'\bsue-?for\b', 'suelo,'),
    (r'\bgran•\s*des\b', 'grandes'),
    (r'\batencón\b', 'atención'),
    (r'\bOcularmente\b', 'ticularmente'),
    (r'\bPCEprestarS\b', 'PCE prestará'),
    (r'\bfarndta\b', 'familia'),
    (r'\bigualdadjuridica\b', 'igualdad jurídica'),
    (r'\bsentim\s*do\b', 'sentido'),
    (r'\blabora"\b', 'laborará'),
    (r'\bp/anificación\b', 'planificación'),
    (r'\bsubnorma/esr\b', 'subnormales,'),
    (r'\bindispensab/e\b', 'indispensable'),
    (r'\be//o\b', 'ello'),
    (r'\beconómicost\b', 'económicos,'),
    (r'\bso•\s*cia/es\b', 'sociales'),
    (r'\bdefeñsa\b', 'defensa'),
    (r'\bPCÉ\b', 'PCE'),
    (r'\bdefenden\b', 'defender.'),
    (r'\bextranjero\b', 'extranjero'),
    (r'»', ','),
    (r'\*', ','),
    (r'•', ''),
    (r'„', ','),
]


def col_of(page: int, x0: int) -> int:
    if page == 5:
        return 0 if x0 < 1200 else 1
    if x0 < 900:
        return 0
    if x0 < 1750:
        return 1
    if x0 < 2550:
        return 2
    return 3


def clean_ocr(text: str) -> str:
    # Join hyphenated line breaks first
    text = re.sub(r'(\w)-\s+(\w)', r'\1\2', text)
    for pattern, repl in OCR_FIXES:
        text = re.sub(pattern, repl, text)
    text = re.sub(r'\s+([,.;:!?])', r'\1', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\.\.+', '.', text)
    return text.strip()


def load_ordered_lines() -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    for p in (2, 3, 4, 5):
        raw = json.loads((OCR_DIR / f'p{p}.json').read_text(encoding='utf-8'))
        raw.sort(key=lambda item: (col_of(p, item['x0']), item['y0']))
        for item in raw:
            t = item['t'].strip()
            if not t or t in NOISE_LINES:
                continue
            out.append((p, t))
    return out


# Section start markers (regex on raw OCR line -> roman key)
ROMAN_MARKERS = [
    (r'^L[—\-]+POR UN VOTO', 'I'),
    (r'^11\.[—\-]+\s*EL VOTO COMUNISTA', 'II'),
    (r'^111\.[—\-]+\s*BASES PARA UN PACTO', 'III'),
    (r'^PARA AFRONTAR LA CRISIS', 'IV'),
    (r'^vm[—\-]+\s*POR UN PLAN DE SANEAMIENTO', 'V'),
    (r'^VI\.[—\-]+\s*MEDIDAS SOCIALES', 'VI'),
    (r'^VII\.[—\-]+\s*RECUPERACION', 'VII'),
    (r'^VIII\.[—\-]+\s*POR UN CODIGO', 'VIII'),
    (r'^IX\.[—\-]+\s*POR UNA PLANIFICACION', 'IX'),
    (r'^X,[—\-]+\s*TRANSFORMACI', 'X'),
    (r'^XI\.[—\-]+\s*POR UNA CULTURA', 'XI'),
    (r'^XII\.[—\-]+\s*SANIDAD', 'XII'),
    (r'^XIII,[—\-]+\s*POR UN NUEVO URBANISMO', 'XIII'),
    (r'^XIV\.[—\-]+\s*DERECHOS DE LA FAMILIA', 'XIV'),
    (r'^XV\.[—\-]+\s*IGUALDAD DE LA MUJER', 'XV'),
    (r'^xvl\.[—\-]+\s*DEFENSA DE LOS TRABAJADORES', 'XVI'),
    (r'^XVII\.[—\-]+\s*LA DEFENSA NACIONAL', 'XVII'),
    (r'^XVIII\.[—\-]+\s*iVOTAR', 'XVIII'),
]

HEADING_CONTINUATIONS = {
    'POR LA DEMOCRACIA',
    'CONSTITUCIONAL POR UNAS CORTES',
    'CONSTITUYENTES',
    'ECONOMICA tos TRABAJADORES',
    'DEBEN OCUPAR EL ESPACIO QUE LES',
    'CORRESPONDE EN LOS ORGANOS DEL',
    'PODER POLITICO',
    "LA ECONOMIA 'Y NUEVAS FORMAS DE",
    'DESARROLLO ECONOMICO',
    'DEMOCRATICO',
    'CAMPO',
    'LA POLITICA PESQUERA',
    'LOS TRABAJADORES',
    'DEMOCRATICA',
    'DE LA ENSEÑANZA',
    'POR LA PROTECCION DEL MEDIO',
    'AMBIENTE',
    'EMIGRADOS',
    'Y ORDEN PUBLICO',
    'DEL PCEI',
}


def split_sections(lines: list[tuple[int, str]]) -> dict[str, list[tuple[int, str]]]:
    sections: dict[str, list[tuple[int, str]]] = {}
    current = None
    for page, text in lines:
        matched = None
        for pat, key in ROMAN_MARKERS:
            if re.match(pat, text):
                matched = key
                break
        if matched:
            current = matched
            sections[current] = []
            continue
        if current is None:
            continue
        if text in HEADING_CONTINUATIONS:
            continue
        sections[current].append((page, text))
    return sections


def split_numbered_items(raw_lines: list[tuple[int, str]], starts: list[str]) -> list[tuple[int, str]]:
    """Split a numbered list section using exact prefix regexes for each item."""
    items: list[tuple[int, list[str]]] = []
    idx = 0
    for page, text in raw_lines:
        if idx < len(starts) and re.match(starts[idx], text):
            cleaned_head = re.sub(starts[idx], '', text).strip()
            items.append((page, [cleaned_head] if cleaned_head else []))
            idx += 1
        elif items:
            items[-1][1].append(text)
    return [(pg, clean_ocr(' '.join(parts))) for pg, parts in items]


def split_by_start_phrases(raw_lines: list[tuple[int, str]], starts: list[str]) -> list[tuple[int, str]]:
    """Group paragraphs in prose sections starting at specified line prefixes."""
    items: list[tuple[int, list[str]]] = []
    idx = 0
    for page, text in raw_lines:
        if idx < len(starts) and re.match(starts[idx], text):
            items.append((page, [text]))
            idx += 1
        elif items:
            items[-1][1].append(text)
    return [(pg, clean_ocr(' '.join(parts))) for pg, parts in items]


# Explicit category assignment per measure number (1..39) using src/data/taxonomia.json ids.
CATEGORY_BY_N = {
    1: 'democracia',
    2: 'justicia',
    3: 'democracia',
    4: 'democracia',
    5: 'social',
    6: 'democracia',
    7: 'territorio',
    8: 'territorio',
    9: 'democracia',
    10: 'democracia',
    11: 'exterior',
    12: 'fiscalidad',
    13: 'empleo',
    14: 'fiscalidad',
    15: 'social',
    16: 'fiscalidad',
    17: 'vivienda',
    18: 'administracion',
    19: 'administracion',
    20: 'rural',
    21: 'rural',
    22: 'rural',
    23: 'rural',
    24: 'rural',
    25: 'rural',
    26: 'rural',
    27: 'rural',
    28: 'rural',
    29: 'rural',
    30: 'rural',
    31: 'empleo',
    32: 'educacion',
    33: 'educacion',
    34: 'innovacion',
    35: 'identidad',
    36: 'sanidad',
    37: 'vivienda',
    38: 'familia',
    39: 'social',
    40: 'inmigracion',
    41: 'defensa',
    42: 'seguridad',
}


def detect_matches(text: str, patterns: dict[str, str]) -> list[str]:
    return [name for name, pat in patterns.items() if re.search(pat, text, re.IGNORECASE)]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('pdf', nargs='?', default=str(DEFAULT_PDF))
    parser.add_argument('out', nargs='?', default=str(DEFAULT_OUT))
    parser.add_argument('--depurar', metavar='ARCHIVO')
    args = parser.parse_args()

    pdf_path = Path(args.pdf)
    out_path = Path(args.out)
    doc = fitz.open(pdf_path)

    raw_sections = split_sections(load_ordered_lines())

    # Presentación: Apartados I y II
    pres_i = clean_ocr(' '.join(t for _, t in raw_sections['I']))
    pres_ii = clean_ocr(' '.join(t for _, t in raw_sections['II']))
    presentacion_texto = f'{pres_i}\n\n{pres_ii}'

    # Bloque 1: Bases para un pacto constitucional (Apartado III, 11 puntos)
    # Remove trailing paragraph after item 11 ("EI PCE está dispuesto...")
    sec_iii_lines = []
    for pg, t in raw_sections['III']:
        if t.startswith('EI PCE está dispuesto'):
            break
        sec_iii_lines.append((pg, t))
    m_iii = split_numbered_items(sec_iii_lines, [
        r'^E/\s*libre juego',
        r'^2[—\-]+\s*',
        r'^Los derechos humanos',
        r'^4\.\s*[—\-]+\s*',
        r'^5\s*[—\-]+\s*',
        r'^6,[—\-]+\s*',
        r'^La autonomía para',
        r'^&\s*[—\-]+\s*',
        r'^9\.[—\-]+\s*',
        r'^10-[—\-]+\s*',
        r'^I L\s*',
    ])
    # Restore prefix lost on items 1, 3, 7, 8
    m_iii[0] = (m_iii[0][0], 'El libre juego ' + m_iii[0][1])
    m_iii[2] = (m_iii[2][0], 'Los derechos humanos ' + m_iii[2][1])
    m_iii[6] = (m_iii[6][0], 'La autonomía para ' + m_iii[6][1])
    m_iii[7] = (m_iii[7][0], 'La ' + m_iii[7][1])

    # Bloque 2: Plan de saneamiento económico y planificación democrática (V + IX)
    sec_v_lines = raw_sections['V']
    v_plan_idx = next(i for i, (_, t) in enumerate(sec_v_lines) if t.startswith('Este plan económico'))
    v_prose = sec_v_lines[:v_plan_idx]
    v_points = sec_v_lines[v_plan_idx + 1:]

    m_v_prose = split_by_start_phrases(v_prose, [
        r'^Si antes y después',
        r'^La defensa del poder',
    ])
    m_v_points = split_numbered_items(v_points, [
        r'^[—\-]+\s*En una reforma',
        r'^2\.[—\-]+\s*',
        r'^[—\-]+\s*En e/ contro/',
        r'^4,\s*-7\s*',
        r'^eI saneamiento',
    ])
    m_v_points[0] = (m_v_points[0][0], 'En una reforma ' + m_v_points[0][1])
    m_v_points[2] = (m_v_points[2][0], 'En el control ' + m_v_points[2][1])
    m_v_points[4] = (m_v_points[4][0], 'En el saneamiento ' + m_v_points[4][1])

    m_ix = [(raw_sections['IX'][0][0], clean_ocr(' '.join(t for _, t in raw_sections['IX'])))]

    # Bloque 3: Campo y política pesquera (VI + VII)
    m_vi = split_numbered_items(raw_sections['VI'], [
        r'^1\.\s*',
        r'^Establecer precios',
        r'^3\.[—\-]+\s*',
        r'^4[—\-]+\s*',
        r'^5\.[—\-]+',
        r'^6,[—\-]+\s*',
        r'^7\.[—\-]+',
        r'^8\.\s*',
        r'^9\.\s*',
        r'^\{O\.\s*[—\-]+',
    ])
    m_vi[1] = (m_vi[1][0], 'Establecer precios ' + m_vi[1][1])
    m_vii = [(raw_sections['VII'][0][0], clean_ocr(' '.join(t for _, t in raw_sections['VII'])))]

    # Bloque 4: Derechos laborales, servicios públicos, derechos sociales y defensa (VIII, X..XVII)
    m_viii = [(raw_sections['VIII'][0][0], clean_ocr(' '.join(t for _, t in raw_sections['VIII'])))]
    m_x = split_by_start_phrases(raw_sections['X'], [
        r'^E/ PCE defiende',
        r'^Las universidades habrán',
        r'^Será preciso un gran esfuerzo',
    ])
    m_xi = [(raw_sections['XI'][0][0], clean_ocr(' '.join(t for _, t in raw_sections['XI'])))]
    m_xii = [(raw_sections['XII'][0][0], clean_ocr(' '.join(t for _, t in raw_sections['XII'])))]
    m_xiii = [(raw_sections['XIII'][0][0], clean_ocr(' '.join(t for _, t in raw_sections['XIII'])))]
    m_xiv = [(raw_sections['XIV'][0][0], clean_ocr(' '.join(t for _, t in raw_sections['XIV'])))]
    m_xv = [(raw_sections['XV'][0][0], clean_ocr(' '.join(t for _, t in raw_sections['XV'])))]
    m_xvi = [(raw_sections['XVI'][0][0], clean_ocr(' '.join(t for _, t in raw_sections['XVI'])))]
    m_xvii = split_by_start_phrases(raw_sections['XVII'], [
        r'^En relación con la defensa',
        r'^E/ PCÉ propugnará',
    ])

    bloques = [
        {'id': 1, 'titulo': 'Bases para un pacto constitucional', 'lema': 'Por unas Cortes Constituyentes', 'cita': '', 'intro': '', 'pagina': 2},
        {'id': 2, 'titulo': 'Saneamiento de la economía y planificación democrática', 'lema': '', 'cita': '', 'intro': '', 'pagina': 3},
        {'id': 3, 'titulo': 'Medidas sociales para el campo y política pesquera', 'lema': '', 'cita': '', 'intro': '', 'pagina': 3},
        {'id': 4, 'titulo': 'Derechos laborales, servicios públicos y libertades sociales', 'lema': '', 'cita': '', 'intro': '', 'pagina': 4},
    ]

    section_specs = [
        ('1.1', 1, 'Bases para un pacto constitucional por unas Cortes Constituyentes', 2, m_iii),
        ('2.1', 2, 'Por un plan de saneamiento de la economía', 3, m_v_prose + m_v_points),
        ('2.2', 2, 'Por una planificación democrática', 4, m_ix),
        ('3.1', 3, 'Medidas sociales para el campo', 3, m_vi),
        ('3.2', 3, 'Recuperación y desarrollo de la política pesquera', 4, m_vii),
        ('4.1', 4, 'Por un Código de Derechos de los Trabajadores', 4, m_viii),
        ('4.2', 4, 'Transformación democrática de la enseñanza y cultura', 4, m_x + m_xi),
        ('4.3', 4, 'Sanidad y nuevo urbanismo', 4, m_xii + m_xiii),
        ('4.4', 4, 'Derechos de la familia, igualdad de la mujer y trabajadores emigrados', 4, m_xiv + m_xv + m_xvi),
        ('4.5', 4, 'Defensa nacional y orden público', 5, m_xvii),
    ]

    secciones = []
    medidas = []
    for sid, bid, stitle, spage, items in section_specs:
        assert len(items) > 0, f'Sección vacía: {sid}'
        secciones.append({
            'id': sid,
            'bloque': bid,
            'titulo': stitle,
            'tituloFrase': make_sentence_case(stitle),
            'intro': '',
            'pagina': spage,
            'subapartados': [],
        })
        for pg, texto in items:
            n = len(medidas) + 1
            titulo = make_sentence_case(make_short_title(texto)).rstrip(' .,:;')
            cat = CATEGORY_BY_N.get(n, 'democracia')
            medidas.append({
                'n': n,
                'bloque': bid,
                'seccion': sid,
                'pagina': pg,
                'subapartado': None,
                'titulo': titulo,
                'tituloFrase': titulo,
                'texto': texto,
                'oculta': False,
                'categoria': cat,
                'colectivos': detect_matches(texto, EXTRA_COLECTIVOS),
                'palancas': detect_matches(texto, EXTRA_PALANCAS),
                'territorios': detect_matches(texto, EXTRA_TERRITORIOS),
                'cifras': [],
                'plazo': None,
                'deroga': None,
            })

    # Verify zero empty blocks or sections
    used_b = {m['bloque'] for m in medidas}
    used_s = {m['seccion'] for m in medidas}
    assert all(b['id'] in used_b for b in bloques), 'Hay bloques vacíos'
    assert all(s['id'] in used_s for s in secciones), 'Hay secciones vacías'

    # Cifras (compromisos cuantificados verificados en el texto)
    cifras = [
        {
            'valor': '18 años',
            'unidad': 'edad de voto',
            'texto': 'derecho de voto para los jóvenes a los 18 años',
            'contexto': 'voto a los 18 años',
            'medida': 6,
        },
        {
            'valor': '4–5 años',
            'unidad': 'horizonte del plan',
            'texto': 'plan económico acordado con sindicatos y empresarios en perspectiva de ingreso en el Mercado Común',
            'contexto': 'cuatro o Cinco años',
            'medida': 12,
        },
    ]
    # Normalize "Cinco" capitalization in measure 12 if needed and verify literals
    for m in medidas:
        m['texto'] = m['texto'].replace('cuatro o Cinco años', 'cuatro o cinco años')
    cifras[1]['contexto'] = 'cuatro o cinco años'
    for c in cifras:
        m = medidas[c['medida'] - 1]
        assert c['contexto'].lower() in m['texto'].lower(), f"Contexto no encontrado en m.{c['medida']}: {c['contexto']}"
        m['cifras'].append(c['contexto'])

    program = {
        'id': 'pce',
        'partido': 'Partido Comunista de España',
        'siglas': 'PCE',
        'color': '#b91c1c',
        'colorClaro': '#f2b8b8',
        'resultados': ['pce'],
        'vacio': False,
        'programa': 'Votar comunista es votar democracia',
        'subtitulo': 'Programa electoral aprobado por el Pleno Ampliado del Comité Central (14-15 de abril de 1977)',
        'elecciones': 'Elecciones generales · 15 de junio de 1977',
        'pdf': '/programas/pce-programa-15j-1977.pdf',
        'fuentePdf': SOURCE_URL,
        'paginas': len(doc),
        'fechaPdf': '1977-04-15',
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'Programa electoral oficial del Partido Comunista de España aprobado en el Pleno Ampliado del Comité Central del 14 y 15 de abril de 1977 en Madrid (Archivo de la Transición).',
            'El PDF original es un folleto escaneado de cinco páginas sin capa de texto; el texto procede de reconocimiento óptico de caracteres (OCR) revisado contra los pliegos originales.',
            'Los apartados I y II se recogen como presentación y las propuestas de los apartados III a XVII se organizan en cuatro bloques, diez secciones y 42 propuestas numeradas en el orden del documento.',
        ],
        'presentacion': {
            'titulo': 'Por un voto democrático',
            'texto': presentacion_texto,
        },
        'cifras': cifras,
        'plazos': [],
        'ordenPlazos': [],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(program, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'PCE 1977: {len(medidas)} propuestas, {len(bloques)} bloques, {len(secciones)} secciones -> {out_path}')

    if args.depurar:
        with open(args.depurar, 'w', encoding='utf-8') as f:
            for m in medidas:
                f.write(f"{m['n']}\t{m['seccion']}\tp.{m['pagina']}\t{m['categoria']}\t{m['titulo']}\n{m['texto']}\n\n")


if __name__ == '__main__':
    main()
