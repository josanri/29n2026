"""Extrae el programa del BNG para las elecciones al Parlamento Europeo (25M 2014, 27 páginas, en gallego).

Maquetación del PDF:
- Página 1: portada.
- Página 2: índice.
- Página 3: presentación.
- Páginas 4 a 27: bloques romanos I–V (el bloque III aparece impreso con errata como «II.» en la pág. 9).
  El bloque II (págs. 6–9) es diagnóstico en prosa sin viñetas de propuesta.
  Las propuestas son viñetas «•» dentro de los bloques I, III, IV y V.

Uso: python scripts/programas/extract_bng_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, unir

CABECERAS = {
    'BNG – BLOQUE NACIONALISTA GALEGO',
    'PROGRAMA ELECCIÓNS EUROPEAS 2014',
}

BLOQUE_TITULOS = {
    1: 'O modelo de construción da Unión Europea',
    2: 'Consecuencias deste modelo: cohesión social, democracia, medio ambiente e paz',
    3: 'A alternativa necesaria para a superación da UE neoliberal',
    4: 'Defensa dos sectores produtivos e voz propia para Galiza na UE',
}


def limpiar_lineas(doc, desde, hasta):
    out = []
    for pnum in range(desde, hasta + 1):
        for raw in doc[pnum - 1].get_text('text').splitlines():
            l = re.sub(r'\s+', ' ', raw.replace('\xad', '')).strip()
            if not l or l in CABECERAS:
                continue
            # Quitar números de página sueltos
            if re.match(r'^\d{1,2}$', l):
                continue
            out.append((pnum, l))
    return out


def presentacion(doc):
    piezas = [l for _, l in limpiar_lineas(doc, 3, 3)]
    return unir(piezas)


def cortar_titulo(texto):
    base = re.split(r'[:.]\s+', texto, maxsplit=1)[0].strip().rstrip('.,;:')
    if len(base) <= 95:
        return base
    return base[:92].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'


def parse(doc):
    lineas = limpiar_lineas(doc, 4, len(doc))
    apartados = []
    ap_map = {}
    puntos = []

    def asegurar(bid, pnum):
        if bid not in ap_map:
            apartados.append({'titulo': BLOQUE_TITULOS[bid], 'pagina': pnum})
            ap_map[bid] = len(apartados)
        return ap_map[bid]

    cur_b = 1
    cur_item = None

    def flush():
        nonlocal cur_item
        if cur_item:
            txt = unir(cur_item['lineas']).strip()
            if txt and len(txt) > 15:
                puntos.append({
                    'apartado': cur_item['apartado'],
                    'pagina': cur_item['pagina'],
                    'titulo': cortar_titulo(txt),
                    'texto': txt,
                })
            cur_item = None

    for pnum, l in lineas:
        # Detectar cambios de bloque romano
        if l.startswith('I. O MODELO DE CONSTRUCIÓN'):
            flush()
            cur_b = 1
            asegurar(cur_b, pnum)
            continue
        if l.startswith('II. A UNIÓN EUROPEA NEOLIBERAL'):
            flush()
            cur_b = None  # diagnóstico sin viñetas
            continue
        if l.startswith('II. AS CONSECUENCIAS DESTE MODELO'):
            flush()
            cur_b = 2
            asegurar(cur_b, pnum)
            continue
        if l.startswith('IV. O BNG, A ALTERNATIVA'):
            flush()
            cur_b = 3
            asegurar(cur_b, pnum)
            continue
        if l.startswith('V. O DEVALAR DA GALIZA'):
            flush()
            cur_b = 4
            asegurar(cur_b, pnum)
            continue

        # Subtítulos numerados cierran la viñeta anterior para no mezclar prosa
        if re.match(r'^\d+(\.\d+)?\.-?\s+[A-ZÁÉÍÓÚÑ]', l):
            flush()
            continue

        if cur_b is None:
            continue

        if l == '•' or l.startswith('• '):
            flush()
            resto = l[1:].strip()
            cur_item = {
                'apartado': asegurar(cur_b, pnum),
                'pagina': pnum,
                'lineas': [resto] if resto else [],
            }
            continue

        if cur_item is not None:
            # Cortar si llega un párrafo de transición sin viñeta demasiado claro
            if l.startswith(('O BNG defenderá nas', 'Así, o BNG defenderá', 'Con estas iniciativas', 'No eido enerxético,', 'A Unión Europea é')):
                flush()
            else:
                cur_item['lineas'].append(l)

    flush()
    return apartados, puntos


EXCEPCIONES_TEXTO = {
    'lingua galega': 'identidad',
    'Carta Europea das Linguas': 'identidad',
    'deporte amador': 'identidad',
    'Protocolo de Kyoto': 'energia',
    'enerxías renovábeis': 'energia',
    'eficiencia enerxética': 'energia',
    'residuos': 'energia',
    'SOGAMA': 'energia',
    'Rede Natura': 'energia',
    'transporte público': 'infraestructuras',
    'ferroviari': 'infraestructuras',
    'autoestradas do mar': 'infraestructuras',
    'portos': 'infraestructuras',
    'Banco Central Europeo': 'administracion',
    'Banco Europeo de Investimentos': 'administracion',
    'paraísos fiscais': 'fiscalidad',
    'transaccións financeiras': 'fiscalidad',
    'progresividade dos impostos': 'fiscalidad',
    'IVE': 'fiscalidad',
    'Pacto de Estabilidade': 'administracion',
    'Directiva de Retorno': 'inmigracion',
    'Schengen': 'inmigracion',
    'dereito de asilo': 'inmigracion',
    'inmigrantes': 'inmigracion',
    'mulleres': 'social',
    'LGBTI': 'social',
    'orientación sexual': 'social',
    'pensións': 'social',
    'salarios': 'social',
    'emprego': 'empleo',
    'xornada laboral': 'empleo',
    'sinistralidade laboral': 'empleo',
    'universidade': 'educacion',
    'Boloña': 'educacion',
    'ensino': 'educacion',
    'I+D': 'innovacion',
    'software': 'innovacion',
    'naval': 'innovacion',
    'estaleiro': 'innovacion',
    'industria': 'innovacion',
    'PAC': 'rural',
    'agrari': 'rural',
    'lácte': 'rural',
    'pesqueir': 'rural',
    'marisqueo': 'rural',
    'TAC e cotas': 'rural',
    'frota': 'rural',
    'OTAN': 'defensa',
    'militar': 'defensa',
    'guerra': 'defensa',
    'palestino': 'exterior',
    'saharaui': 'exterior',
    'democratización': 'democracia',
    'transparencia': 'democracia',
    'laicismo': 'democracia',
}


CFG = {
    'id': 'bng',
    'partido': 'Bloque Nacionalista Galego',
    'siglas': 'BNG',
    'color': '#5bb5e6',
    'claro': '#cce8f8',
    'programa': 'Eleccións Europeas 2014',
    'subtitulo': 'Programa electoral do BNG para as eleccións ao Parlamento Europeo do 25 de maio de 2014',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/bng-europeas-2014.pdf',
    'paginas': 27,
    'fecha': '2014-04-10',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2014/04/10/programa_europeas_2014.pdf',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Presentación',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas en viñetas de los bloques I, III, IV y V del programa oficial del BNG en gallego (original) para las elecciones europeas del 25M de 2014. El bloque II es análisis sin viñetas.',
    ],
    'categorias': {
        1: 'exterior',
        2: 'social',
        3: 'exterior',
        4: 'rural',
    },
    'excepciones': {},
    'cifras': [
        {
            'valor': '35 horas',
            'unidad': 'de xornada laboral semanal',
            'texto': 'Implantación da xornada laboral de 35 horas',
            'contexto': 'xornada laboral de 35 horas',
            'medida': 19,
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {
        'Derrogar a Directiva de Servizos': 'Directiva de Servizos',
        'directivas sobre retorno da inmigración': 'Directivas sobre retorno da inmigración',
        'medios de comunicación, derrog': 'Normas contrarias á Carta Europea de Linguas Rexionais e Minoritarias',
        'Pacto do Euro Plus (2011)': 'Pacto do Euro Plus (2011) e Pacto Europeo de Estabilidade e Crecemento (2012)',
        'Principio de Estabilidade Relativa': 'Principio de Estabilidade Relativa',
    },
}

if __name__ == '__main__':
    import sys, fitz
    _doc = fitz.open(sys.argv[1])
    _ap, _pts = parse(_doc)
    _exc = {}
    for _idx, _p in enumerate(_pts, 1):
        _t = _p['texto']
        for _k, _cat in EXCEPCIONES_TEXTO.items():
            if _k in _t:
                _exc.setdefault(_cat, []).append(_idx)
                break
    CFG['excepciones'] = _exc
    ejecutar(CFG, parse)
