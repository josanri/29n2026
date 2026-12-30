"""Extrae el programa electoral del MCPV–OEC (edición valenciana) para las generales del 1 de marzo de 1979.

Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la Democracia,
signatura AD_022_042).

Uso:
  python scripts/programas/extract_mcpv_oec_1979.py [pdf] [out]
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
ELECCION = '1979/generales'
DEFAULT_PDF = ROOT / f'public/{ELECCION}/programas/mcpv-oec-programa-1m-1979.pdf'
DEFAULT_OUT = ROOT / f'src/data/{ELECCION}/programas/mcpv-oec.json'
TRANSCRIPCION = ROOT / f'scripts/data/{ELECCION}/mcpv-oec-transcripcion.txt'
CATALOGO = 'https://a3w-ua.odilo.es/portalArchivo/seleccionopac?action=inicio&OP=OP999&usr=consulta&PT=PT000006'
SIGNATURA = 'AD_022_042'
PAGINAS = 16

BLOQUES_DEF = [
    (1, 'Ruptura democràtica i drets dels pobles', 3, [str(i) for i in range(1, 6)]),
    (2, 'Resistència obrera, economia i autonomia', 4, [str(i) for i in range(6, 13)]),
    (3, 'Camp, dones i joventut', 7, [str(i) for i in range(13, 23)]),
    (4, 'Territori, salut, ensenyança i política exterior', 9, [str(i) for i in range(23, 36)]),
    (5, 'Iniciatives parlamentàries: Estatut, Llei Antifeixista i Avortament', 14, ['36', '37', '38']),
]

MEDIDAS_META = {
    '1': ("Sanejar l'aparell de l'Estat heretat del franquisme", 'administracion'),
    '2': ('Dissoldre les organitzacions feixistes i prohibir la premsa colpista', 'seguridad'),
    '3': ("Recolzar el dret d'autodeterminació d'Euskadi", 'territorio'),
    '4': ('Referèndum democràtic entre República i Monarquia', 'democracia'),
    '5': ('Reformar la Constitució per ampliar drets col·lectius i de les dones', 'democracia'),
    '6': ("Lluita contra els topalls salarials i extensió de l'assegurança d'atur", 'empleo'),
    '7': ('Reconeixement immediat de tots els drets sindicals', 'empleo'),
    '8': ('Reforma fiscal progressiva i control obrer del crèdit i la producció', 'fiscalidad'),
    '9': ('Reforma agrària i nacionalització dels sectors productius estratègics', 'rural'),
    '10': ('Autodeterminació del País Valencià i República Federal', 'territorio'),
    '11': ('Generalitat democràtica al servei dels treballadors i Senyera quatribarrada', 'identidad'),
    '12': ('Normalització del valencià i cooperació amb Catalunya i les Illes Balears', 'identidad'),
    '13': ('Sous estables al camp, Seguretat Social agrària i preus justos', 'rural'),
    '14': ("Lluita contra l'atur femení i serveis col·lectius gratuïts", 'social'),
    '15': ("Sexualitat lliure, centres feministes d'orientació i llei de l'avortament", 'sanidad'),
    '16': ('Eliminar la discriminació sexista i introduir educació sexual a les escoles', 'educacion'),
    '17': ('Llei que prohibisca i penalitze els comportaments masclistes', 'justicia'),
    '18': ('Llei de divorci amb garantia de mitjans econòmics per a la dona', 'familia'),
    '19': ('Treball juvenil amb igual salari i supressió de l’aprenentatge juvenil', 'empleo'),
    '20': ('Plens drets sindicals per a la joventut treballadora', 'empleo'),
    '21': ('Codi de Drets de la Joventut i majoria d’edat civil i penal als 18 anys', 'democracia'),
    '22': ('Eliminació de la repressió sexual contra la joventut', 'social'),
    '23': ('Ordenació racional del territori contra l’especulació del sòl i l’habitatge', 'vivienda'),
    '24': ('Prioritat als vianants, les bicicletes i el transport públic', 'infraestructuras'),
    '25': ('Paralitzar el programa nuclear i suspendre la central de Cofrents', 'energia'),
    '26': ('Responsabilitats per destrosses ecològiques com El Saler i més zones verdes', 'rural'),
    '27': ('Democratitzar la Seguretat Social sota la Generalitat i hospitals comarcals', 'sanidad'),
    '28': ('Control popular de la indústria farmacèutica', 'sanidad'),
    '29': ('Escolarització total i gratuïta fins als 18 anys en escola laica', 'educacion'),
    '30': ('Supressió de l’ensenyança religiosa i privada i escola pública participativa', 'educacion'),
    '31': ('Descentralització educativa sota la Generalitat i ensenyança en valencià', 'educacion'),
    '32': ('Augmentar el pressupost públic per a la creació de centres educatius', 'educacion'),
    '33': ('Control democràtic de la televisió i emissions diàries d’Aitana en valencià', 'identidad'),
    '34': ('Neutralitat exterior, fi de les bases nord-americanes i rebuig a l’OTAN', 'defensa'),
    '35': ('Reconeixement de la República Àrab Sahrauí Democràtica i fi de venda d’armes', 'exterior'),
    '36': ("Defensa parlamentària de l'Avantprojecte d'Estatut d'Autonomia del País Valencià", 'territorio'),
    '37': ('Projecte de Llei Antifeixista de dissolució i incautació de béns', 'justicia'),
    '38': ("Projecte de Llei sobre l'Avortament gratuït, lliure i sense límit d'edat", 'sanidad'),
}

CIFRAS = [
    ('21', '18', 'años', 'Mayoría de edad civil y penal a los 18 años', "fixe la majoria d'edat civil i penal als 18 anys"),
    ('29', '18', 'años', 'Escolarización total y gratuita hasta los 18 años', "fins als 18 anys d'edat"),
]
PLAZOS = [
    ('7', 'Immediat', 'Immediat reconeixement de tots els drets sindicals'),
]
ORDEN_PLAZOS = ['Immediat']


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


def coincidencias(texto: str, patrones: dict[str, str]) -> list[str]:
    return [nombre for nombre, patron in patrones.items() if re.search(patron, texto, re.IGNORECASE)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('pdf', nargs='?', type=Path, default=DEFAULT_PDF)
    parser.add_argument('out', nargs='?', type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    doc = fitz.open(args.pdf)
    if len(doc) != PAGINAS:
        raise SystemExit(f'El PDF tiene {len(doc)} páginas y se esperaban {PAGINAS}')

    parrafos = leer_transcripcion(TRANSCRIPCION)
    pres_pars: list[str] = []
    items: dict[str, tuple[int, str]] = {}
    for pagina, texto in parrafos:
        m = re.match(r'^(\d+)\.\s+(.*)$', texto)
        if m:
            items[m.group(1)] = (pagina, m.group(2))
        elif pagina in (2, 3) and not texto.isupper():
            pres_pars.append(texto)

    if sorted(items) != sorted(MEDIDAS_META):
        raise SystemExit(f'Desajuste de medidas: {set(items) ^ set(MEDIDAS_META)}')

    bloques, secciones, medidas = [], [], []
    numero = {str(i): i for i in range(1, 39)}

    for b, titulo, pag, cods in BLOQUES_DEF:
        bloques.append({'id': b, 'titulo': titulo, 'lema': '', 'cita': '', 'intro': '', 'pagina': pag})
        secciones.append({
            'id': f'{b}.1', 'bloque': b, 'titulo': titulo, 'tituloFrase': titulo,
            'intro': '', 'pagina': pag, 'subapartados': [],
        })
        for cod in cods:
            pagina, texto = items[cod]
            m_titulo, categoria = MEDIDAS_META[cod]
            frases_cifra = [c[4] for c in CIFRAS if c[0] == cod]
            plazo = next((p[1] for p in PLAZOS if p[0] == cod), None)
            for cita in frases_cifra + [p[2] for p in PLAZOS if p[0] == cod]:
                if cita not in texto:
                    raise SystemExit(f'Cita {cita!r} ausente en {cod}')
            completo = f'{m_titulo} {texto}'
            medidas.append({
                'n': numero[cod],
                'bloque': b,
                'seccion': f'{b}.1',
                'pagina': pagina,
                'subapartado': None,
                'titulo': m_titulo,
                'tituloFrase': m_titulo,
                'texto': texto,
                'oculta': False,
                'categoria': categoria,
                'colectivos': coincidencias(completo, EXTRA_COLECTIVOS),
                'palancas': coincidencias(completo, EXTRA_PALANCAS),
                'territorios': coincidencias(completo, EXTRA_TERRITORIOS),
                'cifras': frases_cifra,
                'plazo': plazo,
                'deroga': None,
            })

    cifras = [{'valor': v, 'unidad': u, 'texto': t, 'contexto': ctx, 'medida': numero[c]}
              for c, v, u, t, ctx in CIFRAS]
    plazos = [{'plazo': p, 'texto': t, 'medida': numero[c]} for c, p, t in PLAZOS]

    programa = {
        'notaMetodo': (
            'El folleto procede del Archivo General de la Universidad de Alicante (Fondo Archivo de la Democracia, '
            f'signatura {SIGNATURA}), que lo cedió a este sitio para publicarlo íntegro. Es la edición valenciana '
            'del programa electoral de MC–OIC (MCPV–OEC) para las elecciones generales del 1 de marzo de 1979, en '
            'valenciano, distinta de la edición catalana (`mcc-oec`). El PDF de este sitio ({pdf}) separa los ocho '
            'pliegos en 16 páginas en orden de lectura (con la contraportada al final) y añade una capa de texto '
            'invisible revisada contra el escaneo. Las {n} propuestas recogen las reivindicaciones programáticas y '
            'los proyectos de ley de cierre.'
        ),
        'id': 'mcpv-oec',
        'partido': "Moviment Comunista del País Valencià – Organització d'Esquerra Comunista",
        'siglas': 'MCPV–OEC',
        'comunidad': 'Comunitat Valenciana',
        'coalicion': True,
        'color': '#991b1b',
        'colorClaro': '#fee2e2',
        'vacio': False,
        'programa': "El teu vot per a l'esquerra que lluita contra la dreta",
        'subtitulo': 'Edición valenciana del programa electoral de MCPV–OEC para las elecciones generales de 1979',
        'elecciones': 'Elecciones generales · 1 de marzo de 1979',
        'pdf': '/programas/mcpv-oec-programa-1m-1979.pdf',
        'fuentePdf': CATALOGO,
        'fuenteNoOficial': True,
        'pdfOriginal': '/programas/originales/mcpv-oec-programa-1m-1979-ua-ad-022-042-original.pdf',
        'logotipoAgradecimiento': {
            'imagen': '/agradecimientos/archivo-de-la-democracia.png',
            'nombre': 'Archivo de la Democracia — Universidad de Alicante',
        },
        'agradecimiento': (
            'Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la '
            'Democracia). Programa Electoral de MCPV y OEC. 1979. Archivo General de la Universidad de Alicante. Fondo '
            f'Archivo de la Democracia. {SIGNATURA}. Le agradecemos sinceramente su ayuda, que hace posible que '
            'cualquier persona pueda leer hoy este documento.'
        ),
        'paginas': len(doc),
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'El folleto no procede de la web de un partido: es el escaneo del Archivo General de la Universidad de '
            'Alicante, que lo cedió para publicarlo en este sitio. Su reutilización necesita la autorización del '
            'Archivo. «Descargar programa completo» ofrece la copia de lectura página a página con texto buscable; '
            '«Escaneo original» ofrece el escaneo sin cambios (8 pliegos).',
            'Es la edición territorial valenciana (depósito legal M. 2.192-1979) de la candidatura estatal MC–OIC, '
            'junto a la edición catalana (`mcc-oec`). Incluye propuestas específicas para el País Valencià como el '
            'Avantprojecte d’Estatut del 10 de enero de 1979, la suspensión de Cofrentes, El Saler y las emisiones en '
            'valenciano de TVE-Aitana.',
        ],
        'presentacion': {'titulo': "L'herència del franquisme i la política de consens", 'texto': '\n\n'.join(pres_pars)},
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
    print(f'MCPV-OEC 1979 generales: {len(medidas)} propuestas, {len(bloques)} bloques -> {args.out}')


if __name__ == '__main__':
    main()
