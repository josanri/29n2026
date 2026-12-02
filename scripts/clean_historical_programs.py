#!/usr/bin/env python3
"""Clean the analysed programs of the historical general elections (26J 2016, 28A 2019, 10N 2019).

The first extraction (`.cache/historicos/generar_programas.py`) left faults that the pages show:
  - Cs 2016: the five lines of the index were read as measures 1-5, so every number was shifted by five. The program
    is extracted again from its PDF (350 numbered measures, five chapters and their sections). Each measure keeps the
    category of the same text in the first extraction.
  - Podemos 2016 (a catalogue by rooms: «Cocinas», «Salones»…) and PSOE 2016 had no chapters: each measure goes to
    the chapter of its page, from the running header of the PDF.
  - Block titles were cut at 40 characters or written in capitals: they take the titles of the index of each PDF.
  - The PDF hyphenation left words in two pieces («abu sivas», «re caudar»). Two pieces are joined only when the
    joined word is in the vocabulary of the other programs of the site and the second piece is not.

Usage: python scripts/clean_historical_programs.py   (it rewrites the files of `src/data/<election>/programas/`)
"""

from __future__ import annotations

import glob
import json
import re
import subprocess
import unicodedata
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PROGRAMS = {
    '2019/generales': ['podemos', 'vox'],
    'repeticiones/2016/generales': ['cs', 'podemos', 'psoe'],
    'repeticiones/2019/generales': ['podemos', 'pp', 'psoe'],
}

PODEMOS_2019_BLOCKS = [
    'Horizonte verde y nuevo modelo industrial',
    'Horizonte morado y economía de los cuidados',
    'Horizonte digital y nueva economía',
    'Garantías democráticas y de ciudadanía',
    'Garantías de justicia laboral y pensiones',
    'Garantías de justicia social',
    'Garantías de justicia fiscal',
    'Garantías de justicia territorial',
]

# The block titles of the index of each PDF, in the order of the blocks.
BLOCK_TITLES: dict[tuple[str, str], list[str]] = {
    ('2019/generales', 'podemos'): PODEMOS_2019_BLOCKS,
    ('repeticiones/2019/generales', 'podemos'): PODEMOS_2019_BLOCKS,
    ('2019/generales', 'vox'): [
        'España, unidad y soberanía', 'Ley electoral y transparencia', 'Inmigración',
        'Lucha contra el fundamentalismo islámico', 'Defensa, seguridad y fronteras', 'Economía y recursos',
        'Un nuevo sistema impositivo', 'Salud', 'Educación', 'Tradiciones y cultura', 'Vida y familia',
        'España por encima de los partidos políticos', 'Libertades y justicia', 'Justicia independiente y eficaz',
        'Europa e internacional',
    ],
    ('repeticiones/2019/generales', 'pp'): [
        'La Constitución, la unión de todos', 'Una revolución fiscal para la reactivación', 'Por una economía moderna',
        'Por una educación de calidad', 'Más y mejor sociedad del bienestar', 'Más oportunidades para las personas',
        'Una España sostenible con futuro', 'Una mejor democracia', 'Retos globales de una sociedad abierta',
    ],
    ('repeticiones/2019/generales', 'psoe'): [
        'Empleo digno y pensiones justas', 'Feminismo, lucha contra la desigualdad y calidad democrática',
        'Emergencia climática y transición ecológica de la economía', 'Avance científico, tecnológico y transición digital',
        'Estructura territorial', 'España en Europa, España en el mundo',
    ],
}

# The chapters of the 2016 programs by PDF page (first page of each chapter), from the running headers.
PAGE_BLOCKS: dict[tuple[str, str], list[tuple[int, str]]] = {
    ('repeticiones/2016/generales', 'podemos'): [
        (1, 'Presentación'), (4, 'Cocinas'), (12, 'Salones'), (18, 'Iluminación'), (24, 'Despachos'),
        (34, 'Comedores'), (41, 'Dormitorios'), (47, 'Infantil'), (55, 'Baños'), (59, 'Jardín y terraza'),
        (65, 'Queremos, sabemos, podemos'), (91, 'Memoria económica'), (95, 'Acuerdo Unidos Podemos: 50 pasos para gobernar juntos'),
    ],
    ('repeticiones/2016/generales', 'psoe'): [
        (1, 'Introducción'), (22, 'Hacia la España del conocimiento'), (64, 'La defensa de lo público'),
        (140, 'Una economía al servicio de la ciudadanía'), (255, 'El Estado social'),
        (332, 'Nuestra visión de España en el mundo'), (376, 'Reforma constitucional'),
    ],
}

CS_BLOCKS = [
    'Reconstruir la clase media y trabajadora',
    'Unión e igualdad de todos los españoles',
    'Invertir en el presente para ganar el futuro',
    'Regeneración democrática y lucha contra la corrupción',
    'Más protagonismo de España en el mundo y lucha contra el terrorismo',
]
CS_SECTIONS = [
    '1.1. Por un empleo estable y de calidad',
    '1.2. Ayudaremos a los autónomos y emprendedores, verdaderos motores de nuestra economía',
    '1.3. Ahorraremos dinero a todos los españoles eliminando los sobrecostes que pagan por la corrupción y el "capitalismo de amiguetes"',
    '1.4. Un nuevo sistema fiscal que beneficie a los que cumplen para ayudar a la clase media y trabajadora',
    '1.5. Plan de choque social',
    '2.1. Mejor unidos',
    '2.2. Por una sanidad pública, universal y de calidad',
    '2.3. Por un sistema de pensiones justo, sostenible y transparente',
    '2.4. Primero las personas',
    '2.5. Pacto Nacional para la Conciliación Laboral y la Racionalización de Horarios',
    '2.6. Pacto nacional contra la violencia de género',
    '2.7. Protección de la familia e infancia',
    '2.8. Dependencia y diversidad funcional',
    '3.1. Pacto Nacional por la educación',
    '3.2. Una universidad que prepara el presente y el futuro',
    '3.3. Pacto Nacional por la Ciencia',
    '3.4. Pacto Nacional por la Cultura',
    '3.5. Combatir el cambio climático para la protección del medio ambiente',
    '3.6. Agricultura, ganadería y pesca competitiva y sostenible',
    '3.7. Infraestructuras y trasportes',
    '3.8. Turismo de calidad y deporte saludable',
    '4.1. Acabaremos con las duplicidades e instituciones innecesarias: mejores servicios y más recursos para los ciudadanos',
    '4.2. Una Administración sin chanchullos y sin corrupción',
    '4.3. Una nueva ley electoral: una persona un voto',
    '4.4. Partidos transparentes y políticos honrados',
    '4.5. Despolitizaremos la justicia: más eficaz e imparcial',
    '4.6. Parlamentos abiertos a los ciudadanos',
    '4.7. Lucharemos contra el fraude fiscal y los paraísos fiscales',
    '5.1. Cooperación y desarrollo: solidaridad de España con el Mundo',
    '5.2. Más y mejor Europa',
    '5.3. Lucha contra el Terrorismo en colaboración con nuestros socios europeos',
    '5.4. Víctimas del terrorismo: Dignidad y Justicia',
    '5.5. Política de Defensa',
]
# Sub-sections of 3.5 («3.5.1 Cambio climático»): they stay inside 3.5.
CS_SUBSECTIONS = ['3.5.1', '3.5.2', '3.5.3', '3.5.4']


def norm(text: str) -> str:
    decomposed = unicodedata.normalize('NFKD', text)
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in decomposed if not unicodedata.combining(c)).lower())


def first_sentence(text: str) -> str:
    s = re.split(r'(?<=[.!?])\s', text.strip(), maxsplit=1)[0]
    if len(s) > 110:
        s = s[:107].rsplit(' ', 1)[0] + '…'
    return s


# ---- Hyphenation ----

WORD = r'[a-záéíóúñü]+'


def vocabulary(skip: set[Path]) -> Counter[str]:
    counts: Counter[str] = Counter()
    for path in glob.glob(str(ROOT / 'src' / 'data' / '**' / 'programas' / '*.json'), recursive=True):
        if Path(path) in skip:
            continue
        data = json.loads(Path(path).read_text(encoding='utf-8'))
        for m in data.get('medidas', []):
            counts.update(re.findall(WORD, m.get('texto', '').lower()))
    return counts


def join_pieces(text: str, vocab: Counter[str], joined_log: Counter[str]) -> str:
    # A soft hyphen (U+00AD) marks a break inside a word: the two pieces are one word.
    soft = len(re.findall('­', text))
    if soft:
        joined_log['(guion blando)'] += soft
        text = re.sub('­\s*', '', text)
    # The second word is a lookahead, so that the pairs overlap: in «de re caudar» the pair «re caudar» is found
    # after «de re». One of the two pieces is not a word («devolvien do»). A word that was the second piece of a join
    # does not start a new one.
    tail_at = -1

    def repl(match: re.Match) -> str:
        nonlocal tail_at
        a, b = match.group(1), match.group(2)
        joined = (a + b).lower()
        if match.start() != tail_at and not b[0].isupper() and vocab[joined] >= 2 and (vocab[b.lower()] == 0 or vocab[a.lower()] == 0):
            joined_log[f'{a} {b}'] += 1
            tail_at = match.end()
            return a
        return match.group(0)
    return re.sub(rf'\b({WORD}) (?=({WORD})\b)', repl, text, flags=re.IGNORECASE)


# ---- Cs 2016 ----

def cs_2016(old: dict) -> tuple[list[dict], list[dict], list[dict]]:
    pdf = ROOT / 'public' / 'repeticiones' / '2016' / 'generales' / 'programas' / 'cs-programa-2016.pdf'
    old_category = {norm(m['texto'])[:60]: m['categoria'] for m in old['medidas']}
    section_by_key = {norm(s.split(' ', 1)[1]): s for s in CS_SECTIONS}
    block_by_key = {norm(b): b for b in CS_BLOCKS}

    measures: list[dict] = []
    block = section = None
    expected = 1
    pending_heading = ''
    for page in range(3, 47):
        text = subprocess.run(['pdftotext', '-enc', 'UTF-8', '-f', str(page), '-l', str(page), str(pdf), '-'], capture_output=True, check=True).stdout.decode('utf-8')
        # A measure can start in the line of the one before it: «… habitual. 46. Modificaremos …».
        text = re.sub(r'(?<=[.:;)»"])\s+(?=\d{1,3}\.\s+[A-ZÁÉÍÓÚÑ¿"«“])', '\n', text)
        for raw in text.split('\n'):
            line = raw.strip()
            if not line or re.fullmatch(r'\d{1,2}', line):
                continue
            key = norm(line)
            # The rest of a heading of two lines.
            if pending_heading and pending_heading.startswith(key):
                pending_heading = pending_heading[len(key):]
                continue
            pending_heading = ''
            m_section = re.match(r'^(\d)\.(\d)\.\s+(.*)', line)
            if m_section:
                body = norm(m_section.group(3))
                match = next((full for k, full in section_by_key.items() if body and k.startswith(body)), None)
                if match:
                    section = match
                    pending_heading = norm(match.split(' ', 1)[1])[len(body):]
                    continue
            if re.match(r'^3\.5\.\d\s', line):
                continue
            m_block = re.match(r'^(\d)\.\s+(.*)', line)
            if m_block and int(m_block.group(1)) <= 5:
                body = norm(m_block.group(2))
                match = next((full for k, full in block_by_key.items() if body and k.startswith(body)), None)
                if match:
                    block = match
                    pending_heading = norm(match)[len(body):]
                    continue
            m_measure = re.match(r'^(\d{1,3})\.\s+(.*)', line)
            if m_measure and int(m_measure.group(1)) == expected:
                measures.append({'n': expected, 'page': page, 'block': block, 'section': section, 'text': m_measure.group(2)})
                expected += 1
                continue
            if measures:
                measures[-1]['text'] += ' ' + line
    assert len(measures) == 350, f'Cs 2016: {len(measures)} measures'

    blocks = [{'id': i + 1, 'titulo': t, 'lema': '', 'cita': '', 'intro': ''} for i, t in enumerate(CS_BLOCKS)]
    block_id = {t: i + 1 for i, t in enumerate(CS_BLOCKS)}
    sections = [
        {'id': f's{s.split(" ", 1)[0].rstrip(".")}', 'bloque': int(s[0]), 'titulo': s.split(' ', 1)[1], 'tituloFrase': s.split(' ', 1)[1], 'intro': '', 'subapartados': []}
        for s in CS_SECTIONS
    ]
    out = []
    missing = 0
    for m in measures:
        text = re.sub(r'\s+', ' ', m['text']).strip()
        category = old_category.get(norm(text)[:60])
        if category is None:
            # The first extraction may have cut the text in another place: the longest common start decides.
            key = norm(text)
            best = max(old['medidas'], key=lambda o: len(os.path.commonprefix([norm(o['texto']), key])))
            category = best['categoria']
            missing += 1
        out.append({
            'n': m['n'], 'bloque': block_id[m['block']], 'seccion': f's{m["section"].split(" ", 1)[0].rstrip(".")}',
            'pagina': m['page'], 'subapartado': None, 'titulo': first_sentence(text), 'tituloFrase': first_sentence(text),
            'texto': text, 'oculta': False, 'categoria': category, 'colectivos': [], 'palancas': [], 'territorios': [],
            'cifras': [], 'plazo': None, 'deroga': None,
        })
    print(f'   Cs 2016: 350 measures, {missing} categories by the closest text')
    return out, blocks, sections


# ---- Blocks by page ----

def blocks_by_page(data: dict, ranges: list[tuple[int, str]]) -> None:
    def title_of(page: int) -> str:
        return [t for start, t in ranges if start <= page][-1]

    used = OrderedDict()
    for m in sorted(data['medidas'], key=lambda m: (m['pagina'], m['n'])):
        used.setdefault(title_of(m['pagina']), None)
    ids = {t: i + 1 for i, t in enumerate(t for _start, t in ranges if t in used)}
    data['bloques'] = [{'id': i, 'titulo': t, 'lema': '', 'cita': '', 'intro': ''} for t, i in ids.items()]
    data['secciones'] = [{'id': f'b{i}', 'bloque': i, 'titulo': t, 'tituloFrase': t, 'intro': '', 'subapartados': []} for t, i in ids.items()]
    for m in data['medidas']:
        m['bloque'] = ids[title_of(m['pagina'])]
        m['seccion'] = f"b{m['bloque']}"


def main() -> None:
    import os  # noqa: F401  (used by cs_2016 through the global name)
    globals()['os'] = os

    files = {(eid, pid): ROOT / 'src' / 'data' / eid / 'programas' / f'{pid}.json' for eid, pids in PROGRAMS.items() for pid in pids}
    vocab = vocabulary(set(files.values()))
    for (eid, pid), path in files.items():
        data = json.loads(path.read_text(encoding='utf-8'))
        print(f'{eid} {pid}')
        if (eid, pid) == ('repeticiones/2016/generales', 'cs'):
            data['medidas'], data['bloques'], data['secciones'] = cs_2016(data)
        if (eid, pid) in PAGE_BLOCKS:
            blocks_by_page(data, PAGE_BLOCKS[(eid, pid)])
        titles = BLOCK_TITLES.get((eid, pid))
        if titles:
            assert len(titles) == len(data['bloques']), f'{eid} {pid}: {len(data["bloques"])} blocks'
            for block, title in zip(data['bloques'], titles):
                block['titulo'] = title
            for section in data['secciones']:
                if section['id'] == f"b{section['bloque']}":
                    section['titulo'] = section['tituloFrase'] = titles[section['bloque'] - 1]
        joined: Counter[str] = Counter()
        for m in data['medidas']:
            m['texto'] = join_pieces(m['texto'], vocab, joined)
            m['titulo'] = join_pieces(m['titulo'], vocab, joined)
            m['tituloFrase'] = join_pieces(m['tituloFrase'], vocab, joined)
        if isinstance(data.get('presentacion'), dict) and data['presentacion'].get('texto'):
            data['presentacion']['texto'] = join_pieces(data['presentacion']['texto'], vocab, joined)
        print(f'   {sum(joined.values())} words joined, e.g. {[k for k, _v in joined.most_common(6)]}')
        data['bloques'] = data['bloques']
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
