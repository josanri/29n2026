"""Shared helpers of the extractors of the programs of regional elections (2026 Aragon and Andalusia).

The tables are the same as the ones of the other extractors: `src/data/taxonomia.json` gives the ids.
Each extractor writes its own `bloques`, `secciones` and `medidas`; this module gives them the common parts:
text cleaning, the keyword tables for target groups, levers and territories, the checks and the JSON writer.
"""
import json
import re
import unicodedata
from collections import Counter

TARGETS = {
    'empresas': r'\bempres(?:a|as|arial|ariales)\b|\bindustri(?:a|as|al|ales)\b|\bcomerci(?:o|os|antes)\b|\bpymes?\b',
    'familias': r'\bfamili(?:a|as|ar|ares)\b|\bconciliaci[oó]n\b|\bpadres\b|\bmadres\b',
    'infancia': r'\binfancia\b|\bniñ(?:o|a|os|as)\b|\bmenores?\b|\balumn(?:o|a|os|as|ado)\b|\badolescentes?\b',
    'inmigrantes': r'\bmigraci(?:ó|o)n\b|\b(?:in)?migrantes?\b|\bextranjer(?:o|a|os|as)\b|\basilad(?:o|a|os|as)\b',
    'jovenes': r'\bj[oó]ven(?:es)?\b|\bjuventud\b|\bjuvenil(?:es)?\b',
    'rural': r'\bagr[ií]col(?:a|as)\b|\bagricultor(?:es|as)?\b|\bganader(?:ía|o|a|os|as)\b|\bsector primario\b|\bmedio rural\b|\bzonas? rurales?\b|\bdespoblaci[oó]n\b',
    'autonomos': r'\baut[oó]nom(?:o|a|os|as)\b|\bemprendedor(?:es|as|a)?\b|\bemprendimiento\b',
    'agentes': r'\bpolic[ií]a(?:l|les|s)?\b|\bguardia civil\b|\bbomberos?\b',
    'mayores': r'\bpersonas mayores\b|\bmayores de \d+\b|\bjubilad(?:o|a|os|as)\b|\benvejecimiento\b|\bpensionistas?\b',
    'discapacidad': r'\bdiscapacidad(?:es)?\b|\bdependencia\b|\bdependientes?\b|\baccesibilidad\b',
    'mujeres': r'\bmujer(?:es)?\b|\bigualdad entre mujeres y hombres\b|\bviolencia de g[eé]nero\b|\bbrecha salarial\b',
    'victimas': r'\bv[ií]ctim(?:a|as)\b',
    'pacientes': r'\bpacientes?\b|\bsanitari(?:o|a|os|as)\b|\bsalud\b|\bhospital(?:es|aria|ario)?\b',
    'funcionarios': r'\bfuncionari(?:o|a|os|as)\b|\bempleados? p[uú]blicos?\b|\bpersonal de la administraci[oó]n\b|\bprofesorado\b|\bdocentes?\b',
}

LEVERS = {
    'ley': r'\bley(?:es)?\b|\bderog(?:ar|aremos|ación)\b|\bnormativa\b|\bdecreto\b|\bmodific(?:ar|aremos)\b|\breglament',
    'impuestos': r'\bfiscal(?:es|idad)?\b|\bimpuesto(?:s)?\b|\bIRPF\b|\btasa(?:s)?\b|\btribut(?:o|os|aci[oó]n|aria|ario)\b|\bdeducci[oó]n(?:es)?\b|\bbonificaci[oó]n(?:es)?\b|\bbonificar',
    'gasto': r'\bfinanciaci[oó]n\b|\binversi[oó]n(?:es)?\b|\bpresupuest(?:o|os|aria|ario)\b|\bayudas?\b|\bsubvenci[oó]n(?:es)?\b|\bbecas?\b|\bfondos?\b|\bpartida\b',
    'organizacion': r'\bcrear\b|\bcreaci[oó]n\b|\boficina\b|\bobservatorio\b|\bconsejo\b|\bmesa\b|\b[oó]rgano\b|\bunidad\b|\bcentro\b',
    'plan': r'\bplan(?:es)?\b|\bestrategia(?:s)?\b|\bprograma(?:s)?\b|\bpacto(?:s)?\b|\bprotocolo(?:s)?\b',
}

# Time commitments: when the measure is applied, never a time inside the measure («en 15 días»).
DEADLINE_RE = re.compile(
    r'\b(?:de forma inmediata|de manera inmediata|inmediatamente|de inmediato|'
    r'en los primeros (?:\d+|seis|tres|doce|cien|100) (?:d[ií]as|meses)(?: de (?:la )?(?:legislatura|gobierno|mandato))?|'
    r'(?:durante|a lo largo de|en|antes de que acabe|antes del final de|hasta el final de) (?:la |esta |la pr[oó]xima )?legislatura|'
    r'antes de (?:20\d\d)|(?:a|para) (?:finales de |principios de )?20\d\d|en el (?:primer|segundo) a[ñn]o de (?:la )?legislatura|'
    r'en el plazo (?:m[aá]ximo )?de (?:un|dos|tres|\d+) (?:a[ñn]os?|meses))\b',
    re.I,
)


# The taxonomy has no category of animal protection: each measure goes to the nearest one (the same criterion as PACMA).
ANIMAL_RULES = [
    (r'tauromaqui|\btoros?\b|corrida|festejo|espect[aá]culo|circo|zool[oó]gic|delfinari|acuario|romer[ií]a|rehala', 'identidad'),
    (r'\bcaza\b|cineg[eé]tic|monter[ií]a|ganader|granja|pesca|fauna|biodiversidad|silvestre|matadero|trashumancia|apicultur', 'rural'),
    (r'\biva\b|deducci[oó]n|bonificaci[oó]n fiscal', 'fiscalidad'),
    (r'zoonosis|rabia|veterinari|sanitari', 'sanidad'),
    (r'educaci[oó]n|escuel|curr[ií]cul|formaci[oó]n', 'educacion'),
    (r'emergencia|incendio|cat[aá]strofe', 'emergencias'),
]


def animal_category(text):
    """Category of a measure of animal protection: laws, penalties and registers go to justice, the rest by topic."""
    for pattern, category in ANIMAL_RULES:
        if re.search(pattern, text, re.I):
            return category
    return 'justicia'


def clean(text):
    text = text.replace('­', '').replace('​', '').replace('ﬁ', 'fi').replace('ﬂ', 'fl')
    return unicodedata.normalize('NFC', re.sub(r'\s+', ' ', text)).strip()


def join_lines(before, after):
    """Joins two lines of a paragraph; a hyphen at the end of the line is a cut word only before lowercase."""
    if before.endswith('­'):
        return before[:-1] + after
    if before.endswith('-') and after[:1].islower() and not re.search(r'\s-$', before):
        return before[:-1] + after
    return f'{before} {after}'


class Text:
    """A text made of paragraphs. `cut()` ends the paragraph; the next line starts a new one."""

    def __init__(self):
        self.paragraphs = []
        self.fresh = True

    def add(self, line):
        if self.fresh or not self.paragraphs:
            self.paragraphs.append(line)
        else:
            self.paragraphs[-1] = join_lines(self.paragraphs[-1], line)
        self.fresh = False

    def cut(self):
        self.fresh = True

    def value(self):
        return '\n\n'.join(clean(p) for p in self.paragraphs if clean(p))


def order_pieces(pieces):
    """Sorts the pieces of a page by line and then by x: pieces whose y differs by less than 4 are on the same line."""
    pieces = sorted(pieces, key=lambda p: p['y'])
    lines, current = [], []
    for piece in pieces:
        if current and piece['y'] - current[0]['y'] >= 4:
            lines.append(current)
            current = []
        current.append(piece)
    if current:
        lines.append(current)
    return [piece for line in lines for piece in sorted(line, key=lambda p: p['x'])]


def found(table, text):
    return [key for key, pattern in table.items() if re.search(pattern, text, re.I)]


def short(title, limit=110):
    title = clean(title).rstrip('.')
    if len(title) <= limit:
        return title
    cut = title[:limit].rsplit(' ', 1)[0]
    return cut.rstrip(',;:') + '…'


def sentence_case(text):
    text = clean(text)
    return text[:1].upper() + text[1:] if text else text


def check_program(program, taxonomy_path='src/data/taxonomia.json'):
    """Stops with an error when the program breaks a rule of the site."""
    with open(taxonomy_path, encoding='utf-8') as handle:
        taxonomy = json.load(handle)
    categories = {c['id'] for c in taxonomy['categorias']}
    target_ids = {c['id'] for c in taxonomy['colectivos']}
    lever_ids = {c['id'] for c in taxonomy['palancas']}
    blocks = {b['id'] for b in program['bloques']}
    sections = {s['id']: s for s in program['secciones']}
    numbers = [m['n'] for m in program['medidas']]
    if numbers != list(range(1, len(numbers) + 1)):
        raise ValueError('The numbers of the measures are not 1..N')
    for measure in program['medidas']:
        if measure['categoria'] not in categories:
            raise ValueError(f"Unknown category {measure['categoria']} in measure {measure['n']}")
        if set(measure['colectivos']) - target_ids or set(measure['palancas']) - lever_ids:
            raise ValueError(f"Unknown target group or lever in measure {measure['n']}")
        if measure['bloque'] not in blocks or measure['seccion'] not in sections:
            raise ValueError(f"Measure {measure['n']} points to a missing block or section")
        if not (measure['titulo'] or measure['texto']):
            raise ValueError(f"Measure {measure['n']} has neither title nor text")
    used_blocks = Counter(m['bloque'] for m in program['medidas'])
    used_sections = Counter(m['seccion'] for m in program['medidas'])
    empty = [b for b in blocks if not used_blocks[b]] + [s for s in sections if not used_sections[s]]
    if empty:
        raise ValueError(f'Blocks or sections with 0 measures: {empty}')
    by_number = {m['n']: f"{m['titulo']} {m['texto']}" for m in program['medidas']}
    for figure in program['cifras']:
        if figure['contexto'] not in by_number[figure['medida']]:
            raise ValueError(f"Figure context not in measure {figure['medida']}: {figure['contexto']}")
    for measure in program['medidas']:
        if measure['deroga'] and 'derog' not in by_number[measure['n']].lower():
            raise ValueError(f"Measure {measure['n']} does not say «derog»")


def write_program(program, out_path, debug_path=None):
    check_program(program)
    if debug_path:
        with open(debug_path, 'w', encoding='utf-8') as handle:
            for m in program['medidas']:
                handle.write(
                    f"{m['n']} [{m['seccion']}/{m['subapartado']}] p{m['pagina']} {m['categoria']}\n"
                    f"  {m['titulo']}\n  {m['texto']}\n"
                )
    with open(out_path, 'w', encoding='utf-8') as handle:
        json.dump(program, handle, ensure_ascii=False, indent=1)
    print('blocks', len(program['bloques']), 'sections', len(program['secciones']), 'measures', len(program['medidas']))
    print('figures', len(program['cifras']), 'deadlines', len(program['plazos']))
    print(Counter(m['categoria'] for m in program['medidas']).most_common())
