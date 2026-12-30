"""Piezas comunes de los extractores sencillos de programas (un apartado = un bloque con una sección).

Un extractor escribe su `parse(doc)`, que devuelve `(apartados, puntos)`, y una configuración `CFG`; después llama a
`ejecutar(CFG, parse)`.

- apartado: {'titulo': str, 'pagina': int}
- punto (una medida): {'apartado': int (1..N), 'pagina': int, 'piezas': [líneas]}   (el título es la primera frase)
  o bien {'apartado', 'pagina', 'titulo': str, 'texto': str}                        (con título propio)

Configuración (`CFG`): id, partido, siglas, color, claro, comunidad (opcional), programa, subtitulo, elecciones,
pdf (ruta pública), fuente, paginas, fecha (opcional), observaciones, presentacion (texto), unidad ('medida' o
'propuesta'), categorias {apartado: id}, excepciones {id: [n]}, cifras, cifras_medida, plazos, orden_plazos, deroga.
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitz  # noqa: E402,F401

from extract_junts import limpiar, titulo_y_texto  # noqa: E402,F401
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402

SOFT = '­'


def unir(piezas):
    """Une líneas: un guion al final de línea seguido de minúscula parte una palabra."""
    resultado = ''
    for pieza in piezas:
        pieza = pieza.strip()
        if not pieza:
            continue
        if resultado.endswith(SOFT):
            resultado = resultado[:-1] + pieza
        elif re.search(r'[a-záéíóúñàèòç]-$', resultado) and re.match(r'[a-záéíóúñàèòç]', pieza):
            resultado = resultado[:-1] + pieza
        else:
            resultado = f'{resultado} {pieza}'.strip()
    return limpiar(resultado.replace(SOFT, ''))


def frase_titulo(texto):
    texto = limpiar(texto).strip().rstrip('.:').strip()
    return texto[:1].upper() + texto[1:].lower() if texto.isupper() else texto[:1].upper() + texto[1:]


def construir(cfg, apartados, puntos):
    bloques = [{'id': i, 'titulo': frase_titulo(a['titulo']), 'lema': a.get('lema', ''), 'cita': a.get('cita', ''),
                'intro': a.get('intro', ''), 'pagina': a['pagina']} for i, a in enumerate(apartados, 1)]
    for b in bloques:
        for mal, bien in cfg.get('retoques_titulos', {}).items():
            b['titulo'] = b['titulo'].replace(mal, bien)
    secciones = []
    for i, (a, b) in enumerate(zip(apartados, bloques), 1):
        if a.get('secciones'):
            for s in a['secciones']:
                tit_s = frase_titulo(s['titulo'])
                for mal, bien in cfg.get('retoques_titulos', {}).items():
                    tit_s = tit_s.replace(mal, bien)
                secciones.append({
                    'id': s['id'], 'bloque': i, 'titulo': tit_s, 'tituloFrase': tit_s,
                    'intro': s.get('intro', ''), 'pagina': s['pagina'],
                    'subapartados': s.get('subapartados', []),
                })
        else:
            secciones.append({'id': f'{i}.1', 'bloque': i, 'titulo': b['titulo'], 'tituloFrase': b['titulo'],
                              'intro': '', 'pagina': b['pagina'], 'subapartados': []})
    excepciones = {n: c for c, lista in cfg.get('excepciones', {}).items() for n in lista}
    medidas = []
    for n, p in enumerate(puntos, 1):
        if 'piezas' in p:
            completo = unir(p['piezas'])
            titulo, sigue = titulo_y_texto(completo)
            titulo = titulo.rstrip(' .:')
            if len(titulo) > 125:
                titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
                texto = completo
            else:
                texto = sigue
        else:
            titulo, texto = limpiar(p['titulo']), p['texto']
            completo = titulo + '. ' + texto
        i = p['apartado']
        seccion_id = p.get('seccion', f'{i}.1')
        cat = excepciones.get(n) or cfg.get('categorias_seccion', {}).get(seccion_id) or cfg['categorias'].get(i, 'democracia')
        medidas.append({
            'n': n, 'bloque': i, 'seccion': seccion_id, 'subapartado': p.get('subapartado'), 'pagina': p['pagina'],
            'titulo': titulo, 'tituloFrase': titulo, 'texto': texto, 'oculta': False,
            'categoria': cat,
            'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': None,
            '_completo': completo,
        })
    usados = {m['bloque'] for m in medidas}
    vacios = set(range(1, len(bloques) + 1)) - usados
    assert not vacios, f'Apartados sin medidas: {sorted(vacios)}'
    if cfg.get('total'):
        assert len(medidas) == cfg['total'], f"Esperadas {cfg['total']} medidas, hay {len(medidas)}"

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras, plazos = [], []
    for cifra in cfg.get('cifras', []):
        m = buscar(cifra['contexto'])
        c = frase_con(m['_completo'], cifra['contexto'])
        if c not in m['cifras']:
            m['cifras'].append(c)
        cifras.append({**cifra, 'medida': m['n']})
    for prueba in cfg.get('cifras_medida', []):
        m = buscar(prueba)
        c = frase_con(m['_completo'], prueba)
        if c not in m['cifras']:
            m['cifras'].append(c)
    for plazo in cfg.get('plazos', []):
        m = buscar(plazo['prueba'])
        assert not m['plazo'], f"La medida {m['n']} tiene dos plazos"
        m['plazo'] = plazo['plazo']
        plazos.append({'plazo': plazo['plazo'], 'texto': plazo['texto'], 'medida': m['n']})
    for prueba, ley in cfg.get('deroga', {}).items():
        m = buscar(prueba)
        assert 'derog' in m['_completo'].lower() or 'derrog' in m['_completo'].lower(), f"La medida {m['n']} no dice «derog»"
        m['deroga'] = ley
    for m in medidas:
        del m['_completo']

    programa = {
        'id': cfg['id'], 'partido': cfg['partido'], 'siglas': cfg['siglas'],
        **({'comunidad': cfg['comunidad']} if cfg.get('comunidad') else {}),
        **({'resultados': cfg['resultados']} if cfg.get('resultados') else {}),
        **({'coalicion': cfg['coalicion']} if 'coalicion' in cfg else {}),
        'color': cfg['color'], 'colorClaro': cfg['claro'], 'vacio': False,
        'programa': cfg['programa'], 'subtitulo': cfg['subtitulo'], 'elecciones': cfg['elecciones'],
        'pdf': cfg['pdf'], 'fuentePdf': cfg['fuente'], 'paginas': cfg['paginas'],
        **({'fuenteNoOficial': True} if cfg.get('fuenteNoOficial') else {}),
        **({'fechaPdf': cfg['fecha']} if cfg.get('fecha') else {}),
        'unidadMedida': cfg.get('unidad', 'medida'),
        'unidadMedidas': 'propuestas' if cfg.get('unidad') == 'propuesta' else 'medidas',
        'observaciones': cfg.get('observaciones', []),
        **({'notaMetodo': cfg['notaMetodo']} if cfg.get('notaMetodo') else {}),
        'presentacion': {'titulo': cfg.get('presentacion_titulo', cfg['programa']), 'texto': cfg.get('presentacion', '')},
        'cifras': cifras, 'plazos': plazos,
        'ordenPlazos': [p for p in cfg.get('orden_plazos', []) if any(x['plazo'] == p for x in plazos)],
        'verbos': [], 'bloques': bloques, 'secciones': secciones, 'medidas': medidas,
    }
    return programa


def ejecutar(cfg, parse, argv=None):
    args = argv if argv is not None else sys.argv[1:]
    doc = fitz.open(args[0])
    assert len(doc) == cfg['paginas'], f"Esperadas {cfg['paginas']} páginas, hay {len(doc)}"
    apartados, puntos = parse(doc)
    if callable(cfg.get('presentacion')):
        cfg = {**cfg, 'presentacion': cfg['presentacion'](doc)}
    programa = construir(cfg, apartados, puntos)
    with open(args[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8') as volcado:
            volcado.write(f"PRESENTACIÓN\n{programa['presentacion']['texto']}\n")
            for b in programa['bloques']:
                volcado.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for m in (m for m in programa['medidas'] if m['bloque'] == b['id']):
                    volcado.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} medidas, {len(programa['bloques'])} bloques")


def columnas(pagina, cortes):
    """Líneas de una página (dict de PyMuPDF) separadas en columnas; `cortes` son los x que empiezan cada columna.
    Devuelve las líneas ordenadas por columna y por y, con `col`, `x`, `y`, `texto`, `fuente`, `tamano`, `color`."""
    resultado = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans)
            if not texto.strip():
                continue
            x = l['bbox'][0]
            col = max(i for i, c in enumerate(cortes) if x >= c - 5)
            resultado.append({'col': col, 'x': x, 'y': l['bbox'][1], 'texto': limpiar(texto), 'bruto': texto,
                              'fuente': spans[0]['font'], 'tamano': spans[0]['size'], 'color': spans[0]['color']})
    return sorted(resultado, key=lambda f: (f['col'], f['y']))
