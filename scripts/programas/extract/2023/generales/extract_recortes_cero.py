"""Extractor del programa electoral de Recortes Cero para el 23J de 2023 (48 páginas, PDF de InDesign).

Estructura del documento:
  - Capítulos I a VII, con portada en una página (números romanos). I a IV son diagnóstico y cuentas, sin propuestas.
    Los capítulos V, VI y VII son los que proponen: pasan a ser los bloques 1, 2 y 3.
  - Apartados «N/ Título» (Montserrat Bold 18 pt, color 0xb489, x = 57). Van arriba de la página y su cuerpo va debajo.
  - Cada propuesta es un punto de lista: una pieza en la fuente Wingdings3 («\\uf075»), una viñeta «•» o una
    numeración «1.», «2.»… delante de la línea (capítulo VI, apartado de cultura; capítulo VII, apartados de ecología).
  - Las frases en grande (24 pt), las cabeceras y los pies de página («Programa electoral», número) no son texto.

Cada propuesta es una medida. Las medidas que no tienen viñeta (el compromiso de sanidad y educación de la página 33
y las seis propuestas de cultura de la página 36) se añaden con las tablas EXTRA.

Uso:
  python scripts/extract_recortes_cero.py [--depurar volcado.txt]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import os
import re
import sys

import pymupdf

sys.path.insert(0, os.path.dirname(__file__))
from extract_2023_common import (
    build_program_json,
    clean_text,
    extract_measure_fields,
    join_lines,
    make_short_title,
    validate_program_dict,
)

PDF = 'public/2023/generales/programas/recortes-cero-programa-2023.pdf'
OUT = 'src/data/2023/generales/programas/recortes-cero.json'
PAGINAS = 48
TOTAL_MEDIDAS = None  # se calcula; el volcado y el README lo repiten

# Páginas de cada capítulo con propuestas (los demás son diagnóstico).
BLOQUES = [
    (1, 'Las fuentes de la Redistribución de la Riqueza', 'De dónde sale el dinero', 20, 27,
     'Reforma fiscal, redistribución salarial, devolución del rescate bancario, deuda pública y corrupción.'),
    (2, 'Los objetivos: lo que podemos hacer redistribuyendo la riqueza', 'Para qué sirve el dinero', 28, 36,
     'Pensiones, reindustrialización, plan contra la inflación, sanidad, educación, ciencia y cultura.'),
    (3, 'Atender las necesidades y derechos de la mayoría', 'Derechos', 37, 47,
     'Juventud y vivienda, igualdad y violencia machista, ecología, democracia, unidad y paz.'),
]

# Apartados «N/»: en el PDF la numeración salta (la quinta lleva «5/» y el índice dice «4/»); se numera por orden.
SECCION_RE = re.compile(r'^(\d)/\s*(.*)$')

SUBTITULOS = {'En sanidad', 'En educación', 'Igualdad salarial YA', 'Violencia de género CERO'}

# Medidas sin viñeta: el apartado y el inicio del párrafo que las abre.
INICIO_EXTRA = {'2.4': 'Necesitamos 39.000'}

# Categoría de cada medida, por el inicio de su texto. Una corrección posterior va a revisiones.json.
CATEGORIAS = [
    ('Acabar con estos regalos', 'fiscalidad'), ('Elevar al 75%', 'fiscalidad'), ('Poniendo un tope', 'empleo'),
    ('Impulsar un gran acuerdo', 'empleo'), ('Canalizar a través', 'empleo'), ('Recortes Cero promoverá', 'innovacion'),
    ('Renegociando una moratoria', 'fiscalidad'), ('Una auditoría de la deuda', 'fiscalidad'),
    ('Un nuevo impuesto a los bancos', 'fiscalidad'), ('Tratar a las tramas', 'justicia'),
    ('Racionalizar el gasto', 'administracion'), ('Blindar las pensiones', 'social'), ('Garantizar una pensión', 'social'),
    ('Ampliar la recogida', 'social'), ('Amliar los Parlamentos', 'social'), ('Crear un banco público', 'innovacion'),
    ('Un plan para reindustrializar', 'innovacion'), ('Que contribuya a eliminar', 'innovacion'),
    ('Impulsar y fortalecer el tejido', 'innovacion'), ('Convertir las ayudas', 'innovacion'),
    ('Impuesto sobre Beneficios', 'fiscalidad'), ('Bajar los precios de 1.000', 'social'),
    ('Cambiar el sistema de fijación', 'energia'), ('Bono energético para familias', 'energia'),
    ('Impulsar la supresión', 'energia'), ('Tasa CERO', 'vivienda'), ('Ley de Vivienda', 'vivienda'),
    ('Bono energético y plan de vivienda', 'vivienda'), ('Desarrollo de los servicios sociales', 'social'),
    ('Reforzar los servicios sociales', 'social'), ('Necesitamos 39.000', 'sanidad'),
    ('Una reestructuración completa', 'sanidad'), ('Aumentar el presupuesto de Sanidad', 'sanidad'),
    ('Una inyección', 'sanidad'), ('Creación de una industria farmacéutica', 'sanidad'),
    ('Necesitamos más recursos', 'educacion'), ('Barracones', 'educacion'), ('Plantillas completas', 'educacion'),
    ('Reforzar la gratuidad', 'educacion'), ('Dar un salto', 'educacion'), ('En la educación Universitaria', 'educacion'),
    ('Reducir las tasas', 'educacion'), ('Revertir los recortes', 'identidad'),
    ('Desarrollar una potente industria cultural', 'identidad'), ('Proteger, poner en valor', 'identidad'),
    ('Desarrollar un tejido cultural', 'identidad'), ('Garantizar el pleno acceso', 'identidad'),
    ('Una nueva Ley de Vivienda', 'vivienda'), ('Una ley de vivienda mucho más', 'vivienda'),
    ('Triplicar la construcción', 'vivienda'), ('Congelación de la subida', 'vivienda'),
    ('Recuperación de las VPO', 'vivienda'), ('Paralización de los desahucios', 'vivienda'),
    ('Apoyamos la Ley de Igualdad', 'social'), ('Exigimos que ninguna mujer', 'social'),
    ('Duplicar el presupuesto para la violencia', 'seguridad'), ('Reforzar la educación sexual', 'educacion'),
    ('Crear un impuesto progresivo', 'energia'), ('Incrementar las multas', 'energia'),
    ('Por una Transición Ecológica', 'energia'), ('Duplicar los fondos destinados', 'emergencias'),
    ('¿Nucleares?', 'energia'), ('Una transición ecológica al servicio', 'energia'),
    ('Crear Asambleas', 'democracia'), ('Revocar inmediatamente', 'democracia'), ('Reforma de la Ley Electoral', 'democracia'),
    ('Nueva Ley de Participación', 'democracia'), ('Potenciar la ampliación', 'social'),
    ('Reforma de la Ley de Extranjería', 'inmigracion'), ('Impedir que dictados', 'democracia'),
    ('Un Frente Amplio', 'democracia'), ('Fortalecer la libre unidad', 'territorio'), ('Apostamos porque la unidad', 'identidad'),
    ('Denunciando la invasión', 'exterior'), ('Apoyando las iniciativas', 'exterior'), ('Respaldo a las medidas', 'defensa'),
    ('Apoyar la ayuda humanitaria', 'exterior'), ('Recortes Cero defendemos que Europa', 'exterior'),
    ('Nos oponemos a la ampliación', 'defensa'), ('Reclamamos el cumplimiento', 'defensa'),
]

TITULOS = {'En la educación Universitaria': 'Convertir en indefinido al personal docente e investigador asociado'}


def lineas(page):
    """Líneas de la página ordenadas por altura y por x, con la fuente de la primera pieza y las piezas unidas."""
    out = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = l['spans']
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            out.append({
                'x': l['bbox'][0], 'y': l['bbox'][1], 'size': spans[0]['size'], 'font': spans[0]['font'],
                'color': spans[0]['color'], 'todo_negrita': all('Bold' in x['font'] for x in spans if x['text'].strip()), 'text': ''.join(s['text'] for s in spans),
            })
    out.sort(key=lambda r: (round(r['y']), r['x']))
    return out


def es_ruido(l):
    t = l['text'].strip()
    if t in ('Programa electoral', 'Elecciones Generales 23J - 2023') or re.fullmatch(r'\d{1,2}', t):
        return True
    return l['size'] >= 20  # frases destacadas en grande


def es_viñeta(l):
    t = l['text']
    return t.startswith('') or t.startswith('•') or l['font'].startswith('Wingdings')


def quitar_viñeta(t):
    return re.sub(r'^[•\s]+', '', t).strip()


def es_apartado(l):
    return l['size'] >= 17 and 'Bold' in l['font'] and SECCION_RE.match(l['text'].strip().replace('\t', ' ')) is not None


def volcar():
    """Recorre el documento y devuelve [{'bloque', 'seccion', 'pagina', 'subtitulo', 'lineas': [...]}]."""
    doc = pymupdf.open(PDF)
    assert doc.page_count == PAGINAS, f'se esperaban {PAGINAS} páginas, hay {doc.page_count}'
    items = []
    seccion = None  # (bloque, n, titulo)
    secciones = []
    sub = ''
    cur = None
    for pno in range(20, 48):
        bloque = next(b[0] for b in BLOQUES if b[3] <= pno <= b[4])
        ls = [l for l in lineas(doc[pno - 1]) if not es_ruido(l)]
        # Apartado: se junta el título de varias líneas (todas a 18 pt en negrita).
        tit = [l for l in ls if l['size'] >= 17 and 'Bold' in l['font']]
        if tit:
            partes = [l['text'].replace('\t', ' ') for l in tit]
            m = SECCION_RE.match(partes[0].strip())
            titulo = join_lines([m.group(2)] + partes[1:]).rstrip('.')
            seccion = (bloque, len([s for s in secciones if s[0] == bloque]) + 1, titulo, pno)
            secciones.append(seccion)
            sub = ''
            cur = None
        if seccion is None or seccion[0] != bloque:
            continue
        for l in ls:
            if l in tit:
                continue
            t = l['text'].strip()
            plano = t.replace('	', ' ')
            num = re.match(r'^(\d)\.\s*	', l['text'])
            negrita = l['todo_negrita'] and not es_viñeta(l)
            mayus = re.fullmatch(r'[A-ZÁÉÍÓÚÑ ]{4,}:?', t) is not None
            if ((negrita or mayus) and not num) or t.rstrip(':') in SUBTITULOS:
                # Subtítulo («Igualdad salarial YA», «ENERGÍA:») o frase de entrada en negrita (no es medida).
                if mayus or t.rstrip(':') in SUBTITULOS:
                    sub = t.rstrip(':').strip()
                cur = None
                continue
            if es_viñeta(l) or num:
                cuerpo = quitar_viñeta(re.sub(r'^\d\.\s*', '', plano) if num else t)
                cur = {'bloque': seccion[0], 'seccion': f'{seccion[0]}.{seccion[1]}', 'pagina': pno, 'sub': sub,
                       'lineas': [cuerpo] if cuerpo else []}
                items.append(cur)
            elif cur is not None:
                cur['lineas'].append(t)
            elif INICIO_EXTRA.get(f'{seccion[0]}.{seccion[1]}') and t.startswith(INICIO_EXTRA[f'{seccion[0]}.{seccion[1]}']):
                cur = {'bloque': seccion[0], 'seccion': f'{seccion[0]}.{seccion[1]}', 'pagina': pno, 'sub': sub,
                       'lineas': [t]}
                items.append(cur)
    doc.close()
    return items, secciones


# Puntos de lista que el PDF junta en uno solo: (texto de la medida, marca donde empieza la segunda parte).
DIVIDIR = ['Cambiar el sistema de fijación', ' -Revocar inmediatamente', 'Recortes Cero defendemos que Europa']
ARREGLOS = [('I+- D+i', 'I+D+i'), ('ganancias.Cambiar', 'ganancias. Cambiar')]


def partir(texto):
    """Divide un punto de lista que contiene dos propuestas; devuelve la lista de textos."""
    for marca in DIVIDIR:
        k = texto.find(marca)
        if k > 0:
            primero, resto = texto[:k].strip(), texto[k:].strip().lstrip('-').strip()
            return [primero] + partir(resto)
    return [texto]


def presentacion():
    doc = pymupdf.open(PDF)
    ls = []
    for pno in (4, 5):
        ls += [l['text'] for l in lineas(doc[pno - 1]) if not es_ruido(l)]
    doc.close()
    texto = join_lines(ls)
    corte = texto.index('Recortes Cero denunciamos')
    return texto[:corte].strip()


def construir(items, secciones):
    medidas = []
    for it in items:
        cuerpo = join_lines(it['lineas'])
        for a, b in ARREGLOS:
            cuerpo = cuerpo.replace(a, b)
        for parte in partir(cuerpo):
            if parte.startswith('Una inyección'):
                parte = parte.replace(': - ', ':\n\n– ').replace(' - ', '\n\n– ')
            titulo = next((v for k, v in TITULOS.items() if parte.startswith(k)), None) or make_short_title(parte)
            medida = extract_measure_fields(
                n=len(medidas) + 1, bloque=it['bloque'], seccion=it['seccion'], titulo=titulo, texto=parte,
                pagina=it['pagina'])
            cat = next((c for k, c in CATEGORIAS if parte.startswith(k)), None)
            if cat is None:
                raise SystemExit(f'Medida sin categoría: {parte[:60]}')
            medida['categoria'] = cat
            if parte.startswith('Revocar inmediatamente'):
                medida['deroga'] = 'Ley Mordaza'
            elif medida.get('deroga'):
                medida['deroga'] = None
            medidas.append(medida)
    bloques = [{'id': b[0], 'titulo': b[1], 'lema': b[2], 'cita': '', 'intro': b[5], 'pagina': b[3]} for b in BLOQUES]
    secs = [{'id': f'{s[0]}.{s[1]}', 'bloque': s[0], 'titulo': s[2], 'tituloFrase': s[2], 'intro': '',
             'pagina': s[3], 'subapartados': []} for s in secciones]
    return bloques, secs, medidas


def main():
    depurar = sys.argv[sys.argv.index('--depurar') + 1] if '--depurar' in sys.argv else None
    items, secciones = volcar()
    bloques, secs, medidas = construir(items, secciones)
    if len(secs) != 16:
        raise SystemExit(f'Se esperaban 16 apartados y hay {len(secs)}')
    if depurar:
        with open(depurar, 'w', encoding='utf-8') as f:
            for m in medidas:
                f.write(f'[{m["n"]} {m["seccion"]} p{m["pagina"]} {m["categoria"]}] {m["titulo"]}\n{m["texto"]}\n\n')
        return
    with open(OUT, encoding='utf-8') as f:
        meta = json.load(f)
    data = build_program_json(
        meta=meta,
        programa='Redistribuir la riqueza',
        subtitulo=f'Programa electoral de Recortes Cero para el 23J ({len(medidas)} medidas)',
        pdf='/programas/recortes-cero-programa-2023.pdf',
        paginas=PAGINAS,
        presentacion_titulo='¿Qué está en juego el 23-J?',
        presentacion_texto=presentacion(),
        bloques=bloques,
        secciones=secs,
        medidas=medidas,
        fuente_pdf='https://www.rtve.es/contenidos/documentos/elecciones_generales_2023/programa_electoral_recortes_cero.pdf',
        fecha_pdf='2023-07-18',
        observaciones=[
            f'Programa electoral de Recortes Cero para el 23J ({PAGINAS} páginas, {len(medidas)} propuestas). '
            'Cada punto de lista de los capítulos V, VI y VII es una medida; los capítulos I a IV (diagnóstico y cuentas) '
            'no tienen propuestas y se resumen en la presentación. La numeración de los apartados del capítulo VI salta '
            '(el índice dice «4/» y «5/», el cuerpo dice «5/» y «6/»): aquí se numeran por orden. '
            'El PDF procede de RTVE, no de la web del partido.'
        ],
    )
    errs = validate_program_dict(data)
    if errs:
        raise SystemExit('\n'.join(errs[:10]))
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f'recortes-cero: {len(bloques)} bloques, {len(secs)} secciones, {len(medidas)} medidas')


if __name__ == '__main__':
    main()
