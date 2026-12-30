"""Extrae el resumen en Lectura Fácil del programa electoral de Podemos–Equo Región de Murcia para las elecciones a la Asamblea Regional de Murcia del 26 de mayo de 2019 (10 páginas).

Maquetación del PDF (Plena inclusión Región de Murcia, 10 páginas):
- Páginas 4-5: «Lo más importante» (resumen inicial; se omite para evitar duplicados).
- Páginas 6-9: 4 bloques temáticos (`Empleo`, `Servicios públicos`, `Igualdad`, `Medio Ambiente`) con titular blanco de 26 pt.
- Dentro de cada bloque: etiquetas `Medida 1`, `Medida 2`, `Medida 3` en `Tahoma-Bold` 14 pt morado (`#673065`, x ≈ 57) con su cuerpo en x ≈ 134-147. Las cajas de glosario en el margen derecho (x > 350) se omiten.

Uso: python scripts/programas/extract_podemos_equo_murcia_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, frase_titulo, unir

PRIMERA = 6
ULTIMA = 9


def parse(doc):
    bloques = []

    for pno in range(PRIMERA, min(ULTIMA, len(doc)) + 1):
        page = doc[pno - 1]
        titulo_blq = None
        etiquetas = []
        cuerpo = []

        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                if y0 > 785:
                    continue
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not texto:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                colors = {s['color'] for s in spans}
                if sz >= 24.0 and 0xffffff in colors:
                    titulo_blq = texto
                    continue
                if x0 > 350:
                    continue
                if re.match(r'^Medida\s+\d+$', texto) and sz >= 13.5:
                    etiquetas.append((y0, texto))
                elif x0 >= 120:
                    cuerpo.append((y0, texto))

        if not titulo_blq or not etiquetas:
            continue
        etiquetas.sort()
        cuerpo.sort()
        meds = []
        for idx, (y_ini, _) in enumerate(etiquetas):
            y_fin = etiquetas[idx + 1][0] - 5.0 if idx + 1 < len(etiquetas) else 800.0
            piezas = [t for y, t in cuerpo if y_ini - 5.0 <= y < y_fin]
            if piezas:
                meds.append({'pagina': pno, 'piezas': piezas})
        if meds:
            bloques.append({'titulo': titulo_blq, 'pagina': pno, 'medidas': meds})

    apartados, puntos = [], []
    for b in bloques:
        apartados.append({'titulo': b['titulo'], 'pagina': b['pagina']})
        for m in b['medidas']:
            completo = unir(m['piezas'])
            completo = re.sub(r'\s+([.,;:])', r'\1', completo)
            titulo = frase_titulo(completo)
            puntos.append({
                'apartado': len(apartados),
                'pagina': m['pagina'],
                'titulo': titulo,
                'texto': completo,
            })
    return apartados, puntos


CFG = {
    'id': 'podemos-equo',
    'partido': 'Podemos – Equo Región de Murcia',
    'siglas': 'Podemos-Equo',
    'comunidad': 'Región de Murcia',
    'color': '#673065',
    'claro': '#e0cbe0',
    'programa': 'Programa electoral 2019 (Lectura fácil)',
    'subtitulo': 'Resumen en lectura fácil del programa electoral de Podemos–Equo para las elecciones a la Asamblea Regional de Murcia del 26 de mayo de 2019',
    'elecciones': 'Elecciones a la Asamblea Regional de Murcia · 26 de mayo de 2019',
    'pdf': '/programas/podemos-equo-lectura-facil-murcia-2019.pdf',
    'paginas': 10,
    'fecha': '2019-05-17',
    'fuente': 'https://mivotocuenta.es/wp-content/uploads/2019/05/programa-podemos-equo-regi%C3%B3n-murcia.pdf',
    'unidad': 'medida',
    'presentacion': '',
    'presentacion_titulo': 'Resumen en lectura fácil',
    'observaciones': [
        'Resumen en lectura fácil adaptado por Plena inclusión Región de Murcia (10 páginas), no es el programa completo.',
        'Las páginas 4 y 5 («Lo más importante») resumen las medidas de los 4 bloques siguientes y no se extraen aparte. Cada «Medida N» de las páginas 6 a 9 cuenta como una medida.',
    ],
    'categorias': {
        1: 'empleo',    # Empleo
        2: 'sanidad',   # Servicios públicos
        3: 'social',    # Igualdad
        4: 'energia',   # Medio Ambiente
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '1.200 €', 'unidad': 'Salario Mínimo',
         'texto': 'apoyar al Gobierno de España para subir el Salario Mínimo hasta los 1.200 euros',
         'contexto': 'subir el Salario Mínimo poco a poco hasta los 1.200 euros'},
        {'valor': '+2.000', 'unidad': 'empleos en educación 0-3',
         'texto': 'crear más de 2.000 empleos extendiendo la educación de 0 a 3 años',
         'contexto': 'Crearemos más de 2.000 empleos haciendo que todos los niños de 0 a 3 años'},
        {'valor': '5.000', 'unidad': 'empleos industriales',
         'texto': 'crear 5.000 empleos mejorando la industria de cada comarca',
         'contexto': 'Crearemos 5.000 empleos mejorando la industria de cada comarca'},
        {'valor': '1 %', 'unidad': 'presupuesto para igualdad',
         'texto': 'invertir como mínimo el 1 % del presupuesto total de la Comunidad en políticas de igualdad',
         'contexto': 'Invertiremos como mínimo el 1% del presupuesto total de la Comunidad'},
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF en lectura fácil de Podemos–Equo Región de Murcia ({pdf}). '
    'Cada uno de los 4 bloques (páginas 6 a 9) es un bloque y cada «Medida N» cuenta como una medida ({n} en total); '
    'el título es su primera frase. El resumen inicial («Lo más importante») y el glosario lateral no se cuentan. '
    'La categoría es la del bloque. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
    'El número de página es el del PDF.'
)

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
