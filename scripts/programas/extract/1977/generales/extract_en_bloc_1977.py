"""Extrae el programa de «En bloc per l'autonomia i el socialisme» (PSPV–MCPV) para las generales de 1977.

Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la Democracia,
signatura AD_808_004_006).

Uso:
  python scripts/programas/extract_en_bloc_1977.py [pdf] [out] [--depurar <archivo>]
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
from extract_2023_common import EXTRA_COLECTIVOS, EXTRA_PALANCAS, EXTRA_TERRITORIOS  # noqa: E402

ROOT = Path(__file__).resolve().parents[5]
ELECCION = '1977/generales'
DEFAULT_PDF = ROOT / f'public/{ELECCION}/programas/en-bloc-programa-15j-1977.pdf'
DEFAULT_OUT = ROOT / f'src/data/{ELECCION}/programas/en-bloc.json'
TRANSCRIPCION = ROOT / f'scripts/data/{ELECCION}/en-bloc-transcripcion.txt'
CATALOGO = 'https://a3w-ua.odilo.es/portalArchivo/seleccionopac?action=inicio&OP=OP999&usr=consulta&PT=PT000006'
SIGNATURA = 'AD_808_004_006'
PAGINAS = 10

BLOQUES_DEF = [
    (1, 'Una nueva Constitución', 4),
    (2, 'Libertad y justicia democrática', 4),
    (3, "L'Estatut d'Autonomia", 4),
    (4, 'Ayuntamientos democráticos', 5),
    (5, 'Un nuevo urbanismo', 5),
    (6, 'Un programa económico', 5),
    (7, 'El campo valenciano', 6),
    (8, 'Pequeña y mediana empresa', 6),
    (9, 'Reforma fiscal', 7),
    (10, 'Derechos del trabajador', 7),
    (11, 'Derechos de la mujer', 8),
    (12, 'La juventud es el futuro', 8),
    (13, 'Una nueva enseñanza', 8),
    (14, 'Sanidad para el pueblo', 9),
    (15, 'Política exterior', 9),
]

MEDIDAS_META = {
    '1.1': ('Constitución democrática federal y derecho a elegir entre Monarquía o República', 'democracia'),
    '2.1': ('Legalización de todos los partidos, libertades sindicales y amnistía total', 'democracia'),
    '2.2': ('Justicia democrática independiente con participación popular y elección judicial', 'justicia'),
    '3.1': ("Estatut d'Autonomia y Generalitat con gobierno, parlamento, tribunales y concierto económico", 'territorio'),
    '3.2': ('Oficialidad del valenciano, conversión en lengua escolar y normalización cultural', 'identidad'),
    '4.1': ('Elecciones municipales libres, Juntas de Distrito, referéndum local y autonomía municipal', 'democracia'),
    '4.2': ('Comarcalización del País Valencià y plan preferente para las comarcas más pobres', 'territorio'),
    '5.1': ('Urbanismo democrático, municipalización del suelo, vivienda popular y transporte colectivo', 'vivienda'),
    '5.2': ('Política contra la contaminación, salvación de la Albufera, fin de Cofrentes y parques naturales', 'energia'),
    '6.1': ('Eliminación del paro con inversiones colectivas, crédito a pymes y subida de salarios mínimos', 'empleo'),
    '6.2': ('Lucha contra la inflación, control de la Seguridad Social y estabilización de precios básicos', 'administracion'),
    '6.3': ('Enjugar la deuda exterior impulsando exportaciones y reduciendo el déficit agrario', 'innovacion'),
    '7.1': ('Precios de garantía por cosecha, seguro agrario oficial y participación en la comercialización', 'rural'),
    '7.2': ('Ley democrática de cooperativas para impulsar el cooperativismo agrario', 'rural'),
    '7.3': ('Expropiación de grandes fincas mal aprovechadas respetando la pequeña y mediana propiedad', 'rural'),
    '7.4': ('Incremento de créditos a labradores reforzando las cajas rurales', 'rural'),
    '7.5': ('Oposición a proyectos contaminantes o autopistas que perjudiquen al campo', 'rural'),
    '7.6': ('Equiparación total de la Seguridad Social agraria al resto de sectores', 'social'),
    '7.7': ('Sindicato unitario, democrático e independiente de labradores y ganaderos', 'rural'),
    '7.8': ('Convenios colectivos del campo con representantes auténticos de los jornaleros', 'empleo'),
    '7.9': ('Supresión del trabajo a destajo y de la desigualdad salarial entre hombre y mujer', 'empleo'),
    '7.10': ('Seguro de paro, vacaciones, formación agraria y jubilación a los 60 años', 'social'),
    '7.11': ('Empresas de transformación de productos agrarios en cada comarca', 'rural'),
    '7.12': ('Programa de uso del mar, precios mínimos garantizados y democratización pesquera', 'rural'),
    '7.13': ('Seguridad Social y derecho de sindicación para los trabajadores del mar', 'social'),
    '8.1': ('Crecimiento industrial autónomo con centros de decisión en el País Valencià', 'innovacion'),
    '8.2': ('Garantizar un crecimiento industrial autosostenido', 'innovacion'),
    '8.3': ('Distribución equilibrada de la actividad industrial en las comarcas', 'territorio'),
    '8.4': ('Evitar la concentración económica, apoyar la industria ligera y superar el retraso tecnológico', 'innovacion'),
    '9.1': ('Reforma fiscal progresiva, lucha contra el fraude y descentralización hacia la Generalitat', 'fiscalidad'),
    '10.1': ('Libertad sindical, devolución del patrimonio de la CNS, derecho de huelga y control obrero', 'empleo'),
    '10.2': ('Salarios mínimos indexados, abolición del despido libre, semana de 40 horas y un mes de vacaciones', 'empleo'),
    '11.1': ('Abolición de leyes discriminatorias, divorcio, amnistía, anticonceptivos y aborto en la Seguridad Social', 'social'),
    '12.1': ('Mayoría de edad a los 18 años, coeducación, reducción del servicio militar y ministerio de juventud', 'democracia'),
    '12.2': ('Derechos de minorías y personas con discapacidad y derogación de la Ley de Peligrosidad Social', 'justicia'),
    '13.1': ('Enseñanza pública, gratuita y aconfesional hasta los 16 años, guarderías e investigación', 'educacion'),
    '14.1': ('Aumentar la aportación estatal a la Seguridad Social y crear un Ministerio de Sanidad', 'sanidad'),
    '14.2': ('Integrar la medicina preventiva, higiene, rehabilitación y reinserción en la Seguridad Social', 'sanidad'),
    '14.3': ('Gestión democrática de los hospitales y control sanitario por los usuarios', 'sanidad'),
    '14.4': ('Control del sector sanitario privado y de la producción y distribución de medicamentos', 'sanidad'),
    '14.5': ('Unidades asistenciales en núcleos rurales y formación de médicos de los pueblos', 'sanidad'),
    '15.1': ('Política exterior neutral, desmantelamiento de bases americanas y Europa federal de los pueblos', 'exterior'),
}

CIFRAS = [
    ('7.10', '60', 'años', 'Jubilación a los sesenta años en el campo', 'jubilación a los sesenta años'),
    ('10.2', '40', 'horas', 'Semana laboral de cuarenta horas', 'semana de cuarenta horas'),
    ('10.2', '1', 'mes', 'Vacaciones pagadas para todos los trabajadores', 'un mes de vacaciones pagadas'),
    ('12.1', '18', 'años', 'Mayoría de edad a los 18 años', 'la mayoría de edad a los 18 años'),
    ('13.1', '16', 'años', 'Enseñanza obligatoria y gratuita hasta los 16 años', 'enseñanza obligatoria y gratuita hasta los 16 años'),
]
PLAZOS = [
    ('4.2', 'De inmediato', 'se beneficiarán de inmediato de un programa de actuación preferente'),
]
ORDEN_PLAZOS = ['De inmediato']
DEROGA = {
    '12.2': 'Ley de Peligrosidad Social',
}


def leer_transcripcion(path: Path) -> list[tuple[int, str]]:
    bloques: list[tuple[int, str]] = []
    pagina = 0
    actual: list[str] = []
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        m = re.fullmatch(r'## (\d+)', line)
        if m:
            if actual and pagina:
                bloques.append((pagina, ' '.join(actual)))
                actual = []
            pagina = int(m.group(1))
            continue
        if not line or line.startswith('#'):
            if actual and pagina:
                bloques.append((pagina, ' '.join(actual)))
                actual = []
            continue
        actual.append(line)
    if actual and pagina:
        bloques.append((pagina, ' '.join(actual)))
    return bloques


def split_numbered(texto: str) -> tuple[str, list[str]]:
    parts = re.split(r'(?:^|\s)(\d+)\)\s+', texto)
    intro = parts[0].strip()
    items = [parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)]
    return intro, items


def coincidencias(texto: str, patrones: dict[str, str]) -> list[str]:
    return [nombre for nombre, patron in patrones.items() if re.search(patron, texto, re.IGNORECASE)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('pdf', nargs='?', type=Path, default=DEFAULT_PDF)
    parser.add_argument('out', nargs='?', type=Path, default=DEFAULT_OUT)
    parser.add_argument('--depurar', type=Path)
    args = parser.parse_args()

    doc = fitz.open(args.pdf)
    if len(doc) != PAGINAS:
        raise SystemExit(f'El PDF tiene {len(doc)} páginas y se esperaban {PAGINAS}')

    parrafos = leer_transcripcion(TRANSCRIPCION)
    pres_pars: list[str] = []
    sec_pars: dict[int, list[tuple[int, str]]] = {b: [] for b, _, _ in BLOQUES_DEF}

    current_sec = 0
    for pagina, texto in parrafos:
        if pagina in (1, 10):
            continue
        if pagina in (2, 3):
            pres_pars.append(texto)
            continue
        if texto.startswith('Ante las graves limitaciones') or texto.startswith('Este programa quiere ser') or texto.startswith('Valencians:') or texto.startswith('País Valencià,'):
            continue
        m_head = re.match(r'^(\d+)\.\s+[A-ZÁÉÍÓÚÑ\'\s]+$', texto)
        if m_head:
            current_sec = int(m_head.group(1))
            continue
        if current_sec:
            sec_pars[current_sec].append((pagina, texto))

    intros: dict[int, str] = {b: '' for b, _, _ in BLOQUES_DEF}
    items: list[tuple[int, str, int, str]] = []  # (bloque, codigo, pagina, texto)

    for b, _, _ in BLOQUES_DEF:
        pars = sec_pars[b]
        if b == 6:
            pag, txt = pars[0]
            intro, subs = split_numbered(txt)
            intros[b] = intro
            for i, sub in enumerate(subs, start=1):
                items.append((b, f'6.{i}', pag, sub))
        elif b == 7:
            pag1, txt1 = pars[0]
            intro1, subs1 = split_numbered(txt1)
            intros[b] = intro1
            for i, sub in enumerate(subs1, start=1):
                items.append((b, f'7.{i}', pag1, sub))
            pag2, txt2 = pars[1]
            _, subs2 = split_numbered(txt2)
            for i, sub in enumerate(subs2, start=12):
                items.append((b, f'7.{i}', pag2, sub))
        elif b == 8:
            pag, txt = pars[0]
            intro, subs = split_numbered(txt)
            intros[b] = intro
            for i, sub in enumerate(subs, start=1):
                items.append((b, f'8.{i}', pag, sub))
        elif b == 11:
            pag, _ = pars[0]
            items.append((b, '11.1', pag, '\n\n'.join(t for _, t in pars)))
        elif b == 14:
            pag, txt = pars[0]
            intro, subs = split_numbered(txt)
            intros[b] = intro
            for i, sub in enumerate(subs, start=1):
                items.append((b, f'14.{i}', pag, sub))
        else:
            for i, (pag, txt) in enumerate(pars, start=1):
                items.append((b, f'{b}.{i}', pag, txt))

    codigos = [c for _, c, _, _ in items]
    if sorted(codigos) != sorted(MEDIDAS_META):
        raise SystemExit(f'Desajuste de medidas: {set(codigos) ^ set(MEDIDAS_META)}')

    bloques, secciones, medidas = [], [], []
    numero = {c: i for i, (_, c, _, _) in enumerate(items, start=1)}

    for b, titulo, pag in BLOQUES_DEF:
        bloques.append({'id': b, 'titulo': titulo, 'lema': '', 'cita': '', 'intro': '', 'pagina': pag})
        secciones.append({
            'id': f'{b}.1', 'bloque': b, 'titulo': titulo, 'tituloFrase': titulo,
            'intro': intros[b], 'pagina': pag, 'subapartados': [],
        })

    for b, codigo, pagina, texto in items:
        titulo, categoria = MEDIDAS_META[codigo]
        frases_cifra = [c[4] for c in CIFRAS if c[0] == codigo]
        plazo = next((p[1] for p in PLAZOS if p[0] == codigo), None)
        for cita in frases_cifra + [p[2] for p in PLAZOS if p[0] == codigo]:
            if cita not in texto:
                raise SystemExit(f'Cita {cita!r} ausente en {codigo}')
        completo = f'{titulo} {texto}'
        medidas.append({
            'n': numero[codigo],
            'bloque': b,
            'seccion': f'{b}.1',
            'pagina': pagina,
            'subapartado': None,
            'titulo': titulo,
            'tituloFrase': titulo,
            'texto': texto,
            'oculta': False,
            'categoria': categoria,
            'colectivos': coincidencias(completo, EXTRA_COLECTIVOS),
            'palancas': coincidencias(completo, EXTRA_PALANCAS),
            'territorios': coincidencias(completo, EXTRA_TERRITORIOS),
            'cifras': frases_cifra,
            'plazo': plazo,
            'deroga': DEROGA.get(codigo),
        })

    cifras = [{'valor': v, 'unidad': u, 'texto': t, 'contexto': ctx, 'medida': numero[c]}
              for c, v, u, t, ctx in CIFRAS]
    plazos = [{'plazo': p, 'texto': t, 'medida': numero[c]} for c, p, t in PLAZOS]

    programa = {
        'notaMetodo': (
            'El folleto procede del Archivo General de la Universidad de Alicante (Fondo Archivo de la Democracia, '
            f'signatura {SIGNATURA}), que lo cedió a este sitio para publicarlo íntegro. Es un escaneo de seis '
            'pliegos sin capa de texto: el PDF de este sitio ({pdf}) corta los pliegos en diez páginas en orden de '
            'lectura (con la contraportada al final) y añade como capa de texto invisible una transcripción revisada '
            'contra el escaneo. Cada apartado del programa y, en los apartados 6, 7, 8 y 14, cada punto numerado '
            'interior constituye una propuesta: {n} propuestas en 15 bloques. Los títulos de cada propuesta y las '
            'categorías principales son asignaciones editoriales; los colectivos, palancas y territorios se detectan '
            'con palabras clave.'
        ),
        'id': 'en-bloc',
        'partido': "En bloc per l'autonomia i el socialisme (PSPV–MCPV)",
        'siglas': 'PSPV–MCPV',
        'comunidad': 'Comunidad Valenciana',
        'coalicion': True,
        'color': '#c81e1e',
        'colorClaro': '#fbd5d5',
        'vacio': False,
        'programa': "En bloc per l'autonomia i el socialisme",
        'subtitulo': 'Programa del Partit Socialista del País Valencià y el Moviment Comunista del País Valencià para las elecciones generales de 1977',
        'elecciones': 'Elecciones generales · 15 de junio de 1977',
        'pdf': '/programas/en-bloc-programa-15j-1977.pdf',
        'fuentePdf': CATALOGO,
        'fuenteNoOficial': True,
        'pdfOriginal': '/programas/originales/en-bloc-programa-15j-1977-ua-ad-808-004-006-original.pdf',
        'fechaPdf': '1977-05-19',
        'logotipoAgradecimiento': {
            'imagen': '/agradecimientos/archivo-de-la-democracia.png',
            'nombre': 'Archivo de la Democracia — Universidad de Alicante',
        },
        'agradecimiento': (
            'Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la '
            "Democracia). Folleto con el programa electoral de En bloc per l'autonomia i el socialisme que surge de "
            'la colaboración entre el Partit Socialista del País Valencià y el Moviment Comunista del País Valencià '
            'para las elecciones de 1977. Archivo General de la Universidad de Alicante. Fondo Archivo de la '
            f'Democracia. {SIGNATURA}. Le agradecemos sinceramente su ayuda, que hace posible que cualquier persona '
            'pueda leer hoy este documento.'
        ),
        'paginas': len(doc),
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'El folleto no procede de la web de un partido: es el escaneo del Archivo General de la Universidad de '
            'Alicante, que lo cedió para publicarlo en este sitio. Su reutilización necesita la autorización del '
            'Archivo. «Descargar programa completo» ofrece la copia de lectura página a página con texto buscable; '
            '«Escaneo original» ofrece el escaneo sin cambios (6 pliegos).',
            'Como explica la nota fechada el 19 de mayo de 1977 en la página 2, la Junta Electoral Central rechazó '
            'esta candidatura, por lo que no llegó a concurrir en las urnas el 15 de junio de 1977 pese a haber '
            'publicado su programa electoral completo.',
        ],
        'presentacion': {
            'titulo': "En bloc per l'autonomia i el socialisme",
            'texto': '\n\n'.join(pres_pars),
        },
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': ORDEN_PLAZOS,
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(programa, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'En bloc 1977: {len(medidas)} propuestas, {len(bloques)} bloques -> {args.out}')


if __name__ == '__main__':
    main()
