"""Extrae el resumen en Lectura Fácil del programa electoral del PSRM-PSOE para las elecciones a la Asamblea Regional de Murcia del 26 de mayo de 2019 (14 páginas).

Maquetación del PDF (Plena inclusión Región de Murcia, 14 páginas):
- Páginas 4-13: 10 bloques temáticos con titular blanco de 26 pt.
- Dentro de cada bloque: etiquetas `Medida 1`, `Medida 2`, `Medida 3` en 14 pt rojo (`#ff0000`, x ≈ 41) con su cuerpo en x ≈ 131. Las cajas de glosario en el margen derecho (x > 350) se omiten.

Uso: python scripts/programas/extract_psrm_psoe_murcia_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA = 4
ULTIMA = 13


def parse(doc):
    bloques = []

    for pno in range(PRIMERA, min(ULTIMA, len(doc)) + 1):
        page = doc[pno - 1]
        titulo_blq = None
        etiquetas = []
        raw_cuerpo = []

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
                    raw_cuerpo.append((y0, x0, texto))

        if not titulo_blq or not etiquetas:
            continue

        # Fusionar guion «-» y texto en la misma y
        raw_cuerpo.sort(key=lambda it: (round(it[0], 1), it[1]))
        cuerpo = []
        for y0, x0, t in raw_cuerpo:
            if cuerpo and abs(cuerpo[-1][0] - y0) < 3.0:
                cuerpo[-1] = (cuerpo[-1][0], (cuerpo[-1][1] + ' ' + t).strip())
            else:
                cuerpo.append((y0, t))

        etiquetas.sort()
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
    'id': 'psoe',
    'partido': 'PSRM-PSOE (Región de Murcia)',
    'siglas': 'PSRM-PSOE',
    'comunidad': 'Región de Murcia',
    'color': '#e30613',
    'claro': '#f7c0c4',
    'programa': 'Programa electoral 2019 (Lectura fácil)',
    'subtitulo': 'Resumen en lectura fácil del programa electoral del PSRM-PSOE para las elecciones a la Asamblea Regional de Murcia del 26 de mayo de 2019',
    'elecciones': 'Elecciones a la Asamblea Regional de Murcia · 26 de mayo de 2019',
    'pdf': '/programas/psrm-psoe-lectura-facil-murcia-2019.pdf',
    'paginas': 14,
    'fecha': '2019-05-21',
    'fuente': 'https://mivotocuenta.es/wp-content/uploads/2019/05/Programa-PSOE-Regi%C3%B3n-de-Murcia.pdf',
    'unidad': 'medida',
    'presentacion': '',
    'presentacion_titulo': 'Resumen en lectura fácil',
    'observaciones': [
        'Resumen en lectura fácil adaptado por Plena inclusión Región de Murcia (14 páginas), no es el programa completo.',
        'Recoge 10 bloques temáticos (páginas 4 a 13) con 3 medidas numeradas por bloque; las introducciones de bloque y el glosario lateral no se cuentan.',
    ],
    'categorias': {
        1: 'social',     # Igualdad
        2: 'social',     # Pobreza
        3: 'social',     # Servicios sociales
        4: 'familia',    # Familias
        5: 'social',     # Jóvenes
        6: 'educacion',  # Educación
        7: 'sanidad',    # Salud
        8: 'vivienda',   # Vivienda
        9: 'empleo',     # Empleo
        10: 'energia',   # Medio Ambiente
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '> 50', 'unidad': 'trabajadores para planes de igualdad',
         'texto': 'planes de igualdad obligatorios para empresas con más de 50 trabajadores',
         'contexto': 'Las empresas con más de 50 trabajadores harán planes para la igualdad'},
        {'valor': '50 % / 3 años', 'unidad': 'contratación de universitarios',
         'texto': 'la Comunidad Autónoma pagará la mitad del coste de contratar a jóvenes universitarios durante 3 años',
         'contexto': 'pagará la mitad del dinero que cuesta contratarlos durante 3 años'},
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF en lectura fácil del PSRM-PSOE ({pdf}). '
    'Cada uno de los 10 bloques (páginas 4 a 13) es un bloque y cada «Medida N» cuenta como una medida ({n} en total); '
    'el título es su primera frase. Las introducciones y el glosario lateral no se cuentan. '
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
