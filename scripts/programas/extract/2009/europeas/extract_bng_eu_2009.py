"""Extrae el programa del BNG para las elecciones al Parlamento Europeo (7J 2009, 16 páginas, en gallego).

Maquetación del PDF:
- Páginas 1 a 2: portada y reverso sin texto.
- Página 3: índice.
- Página 4: sección 1 «A presenza do BNG na Unión Europea» (presentación).
- Páginas 4 a 15: bloques numerados 2 a 8 con subapartados (5.1–5.4, 7.1–7.2) y viñetas `- ` / `• `.
  En los bloques 2, 4 y 5.2 se recogen solo las viñetas de propuesta tras el encabezamiento de compromisos/medidas.

Uso: python scripts/programas/extract_bng_eu_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

CABECERAS_RE = re.compile(r'^(PROGRAMA ELECTORAL\s*\.+|p\.\s*\d+)$', re.I)

BLOQUE_TITULOS = {
    2: 'A alternativa do BNG ao modelo europeo',
    3: 'Galiza, unha nación europea',
    4: 'Por un novo modelo económico e social ante a crise da UE neoliberal',
    5: 'A defensa dos sectores produtivos ante a UE',
    6: 'A defensa dos dereitos democráticos e as liberdades públicas',
    7: 'Cohesión territorial, medio ambiente e enerxía',
    8: 'Unha política internacional multilateral e solidaria',
}


def limpiar_lineas(doc, desde, hasta):
    out = []
    for pnum in range(desde, hasta + 1):
        for raw in doc[pnum - 1].get_text('text').splitlines():
            line = raw.replace('\xad', '').strip()
            if not line or CABECERAS_RE.match(line):
                continue
            out.append((pnum, line))
    return out


def presentacion(doc):
    lineas = limpiar_lineas(doc, 4, 4)
    piezas = []
    dentro = False
    for _, l in lineas:
        if re.match(r'^1\.\s+A PRESENZA DO BNG', l):
            dentro = True
            continue
        if re.match(r'^2\.\s+A ALTERNATIVA DO BNG', l):
            break
        if dentro:
            piezas.append(l)
    return unir(piezas)


def cortar_titulo(texto):
    # Quitar encabezados finales tipo «A defensa dos seguintes...» no aplica; sacar primera cláusula corta.
    base = re.split(r'[:.]\s+', texto, maxsplit=1)[0].strip().rstrip('.,;:')
    if len(base) <= 95:
        return base
    return base[:92].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'


def parse(doc):
    lineas = limpiar_lineas(doc, 4, 15)
    apartados = []
    apartado_idx = {}
    puntos = []

    def asegurar_bloque(num_b, pnum):
        if num_b not in apartado_idx:
            apartados.append({'titulo': BLOQUE_TITULOS[num_b], 'pagina': pnum})
            apartado_idx[num_b] = len(apartados)
        return apartado_idx[num_b]

    cur_b = None
    en_propuestas = False
    cur_item = None

    def flush():
        nonlocal cur_item
        if cur_item:
            txt = unir(cur_item['lineas']).strip()
            if txt:
                puntos.append({
                    'apartado': cur_item['apartado'],
                    'pagina': cur_item['pagina'],
                    'titulo': cortar_titulo(txt),
                    'texto': txt,
                })
            cur_item = None

    for pnum, l in lineas:
        # Detectar cabeceras de bloque principal (2..8)
        m_b = re.match(r'^([2-8])\.\s+([A-ZÁÉÍÓÚÑ].*)$', l)
        if m_b:
            flush()
            cur_b = int(m_b.group(1))
            asegurar_bloque(cur_b, pnum)
            en_propuestas = False
            continue
        if cur_b is None:
            continue

        # Subsecciones que abren bloques de medidas en 5 y 7
        if re.match(r'^5\.(1|2|2\.1|3|4)\.\s+', l) or re.match(r'^7\.(1|2)\.?\s+', l):
            flush()
            en_propuestas = False
            continue

        # Marcadores que abren listas de propuestas (no diagnóstico)
        if any(k in l for k in (
            'seguintes alicerces:',
            'o BNG defenderá:',
            'medidas:',
            'seguintes iniciativas:',
            'económica:',
            'o BNG exercerá nas institucións da Unión Europea:',
            'que invade Europa:',
            'e impulsará:',
            'comprométese a:',
        )):
            flush()
            en_propuestas = True
            continue

        if en_propuestas and l.startswith('- '):
            flush()
            cur_item = {'apartado': apartado_idx[cur_b], 'pagina': pnum, 'lineas': [l[2:].strip()]}
            continue

        if en_propuestas and l.startswith('• ') and cur_item:
            cur_item['lineas'].append('\n\n– ' + l[2:].strip())
            continue

        if cur_item is not None:
            # Cortar si llega un párrafo narrativo nuevo que ya no pertenece a la viñeta
            if l.startswith('Só nunha Europa dos pobos') or l.startswith('O BNG no Parlamento Europeo'):
                flush()
                en_propuestas = False
            else:
                cur_item['lineas'].append(l)

    flush()
    return apartados, puntos


EXCEPCIONES_TEXTO = {
    'lingua galega como oficial': 'identidad',
    'reforma da lei electoral para que Galiza': 'democracia',
    'arquitectura institucional que fortaleza': 'democracia',
    'democratización real das institucións': 'democracia',
    'política internacional de paz': 'defensa',
    'Protocolo de Kyoto': 'energia',
    'progresividade dos impostos': 'fiscalidad',
    'paraísos fiscais e impulso a gravames': 'fiscalidad',
    'Banco Central Europeo': 'administracion',
    'Banco Europeo de Investimentos': 'administracion',
    'estratexia de fomento do emprego': 'empleo',
    'poder adquisitivo dos salarios': 'social',
    'sinistralidade laboral': 'empleo',
    'Pacto de Estabilidade': 'administracion',
    'Directiva dos Servizos': 'administracion',
    'prácticas comerciais abusivas': 'rural',
    'regulación financeira': 'administracion',
    'Regulación do sector aéreo': 'infraestructuras',
    'dereito da poboación, e nomeadamente da mocidade': 'empleo',
    'política universitaria': 'educacion',
    'software non privativo': 'innovacion',
    'Programa Marco de I+D': 'innovacion',
    'I+D e de Innovación': 'innovacion',
    'Fondo Tecnolóxico': 'innovacion',
    'capital risco': 'innovacion',
    'autoestradas do mar': 'infraestructuras',
    'conexións ferroviarias': 'infraestructuras',
    'interconexión dos distintos modos de transporte': 'infraestructuras',
    'Directiva de Retorno': 'inmigracion',
    'regularización das persoas que traballan': 'inmigracion',
    'dereito de asilo': 'inmigracion',
    'laicismo e a aconfesionalidade': 'democracia',
    'opcións sexuais': 'social',
    'tolerancia, igualdade e concienciación': 'social',
    'dereitos sociais como dereitos fundamentais': 'social',
    'estaleiro de Fene': 'innovacion',
    'industria galega': 'innovacion',
    'mobilidade laboral': 'empleo',
    'axudas públicas ao tecido produtivo': 'innovacion',
    'guerra preventiva': 'defensa',
    'OTAN': 'defensa',
    'retirada inmediata dos exércitos': 'defensa',
    'pobo palestino': 'exterior',
}


def construir_cfg_excepciones(puntos):
    # En prog_lib.py las excepciones son por número 1-based; las calculamos tras parsear.
    pass


CFG = {
    'id': 'bng',
    'partido': 'Bloque Nacionalista Galego',
    'siglas': 'BNG',
    'color': '#5bb5e6',
    'claro': '#cce8f8',
    'programa': 'Eleccións Europeas 2009',
    'subtitulo': 'Programa electoral do BNG para as eleccións ao Parlamento Europeo do 7 de xuño de 2009',
    'elecciones': 'Elecciones al Parlamento Europeo · 7 de junio de 2009',
    'pdf': '/programas/bng-europeas-2009.pdf',
    'paginas': 16,
    'fecha': '2009-06-07',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2012/05/10/Programa_Europeas_2009.pdf',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'A presenza do BNG na Unión Europea',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas en viñetas de los apartados 2 a 8 del programa oficial del BNG en gallego (original) para las elecciones europeas del 7J de 2009.',
    ],
    'categorias': {
        1: 'exterior',
        2: 'territorio',
        3: 'administracion',
        4: 'rural',
        5: 'democracia',
        6: 'energia',
        7: 'exterior',
    },
    'excepciones': {},
    'cifras': [
        {
            'valor': '20-20-20',
            'unidad': 'obxectivos enerxéticos e climáticos para 2020',
            'texto': 'Acadar e mesmo superar os obxectivos europeos 20-20-20 de aforro enerxético, redución de emisións e renovábeis',
            'contexto': '20-20-20',
            'medida': 1,
        },
    ],
    'plazos': [
        {
            'plazo': '2014–2020',
            'texto': 'Continuidade do Fondo Tecnolóxico para o período 2014-2020',
            'prueba': '2014-2020',
        },
        {
            'plazo': '2020',
            'texto': 'Acadar e superar os obxectivos europeos de enerxía e clima 20-20-20',
            'prueba': 'cara ao 2020',
        },
    ],
    'orden_plazos': ['2014–2020', '2020'],
    'deroga': {
        'Directiva dos Servizos': 'Directiva dos Servizos e Directiva 2006/115/CE (canon bibliotecario)',
        'Principio de Estabilidade Relativa': 'Principio de Estabilidade Relativa',
        'Directiva de Retorno': 'Directiva de Retorno de inmigrantes',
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
