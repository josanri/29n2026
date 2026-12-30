"""Extrae el programa de Unitat del Poble Valencià (UPV) para las elecciones a las Corts Valencianes de 1983.

Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la Democracia,
signatura AD_DT_002_004).

Uso:
  python scripts/programas/extract_upv_1983.py [pdf] [out] [--depurar <archivo>]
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

ROOT = Path(__file__).resolve().parents[6]
ELECCION = '1983/autonomicas/comunitat-valenciana'
DEFAULT_PDF = ROOT / f'public/{ELECCION}/programas/upv-programa-8m-1983.pdf'
DEFAULT_OUT = ROOT / f'src/data/{ELECCION}/programas/upv.json'
TRANSCRIPCION = ROOT / f'scripts/data/{ELECCION}/upv-transcripcion.txt'
CATALOGO = 'https://a3w-ua.odilo.es/portalArchivo/seleccionopac?action=inicio&OP=OP999&usr=consulta&PT=PT000006'
SIGNATURA = 'AD_DT_002_004'
PAGINAS = 5

BLOQUES_DEF = [
    (1, 'Autogovern, comarcalització i medi ambient', 2, ['1', '2', '3', '4']),
    (2, 'Economia, treball, camp i sanitat', 2, ['5', '6', '7', '8', '9', '10']),
    (3, 'Igualtat, educació, llengua i cultura', 3, ['11', '12', '13', '14', '15', '16', '17']),
    (4, 'Pau, Europa i llibertats democràtiques', 4, ['18', '19', '20', '21']),
]

MEDIDAS_META = {
    '1': ("Reforma de l'Estatut per a una Generalitat amb màxim autogovern", 'territorio'),
    '2': ('Llei de comarcalització, País Valencià, senyera quatribarrada i oficialitat de la llengua', 'identidad'),
    '3': ('Paralització de Cofrentes i Ascó, País Valencià desnuclearitzat i energies renovables', 'energia'),
    '4': ('Llei de protecció del Medi Ambient, recuperació de zones amenaçades i descontaminació', 'rural'),
    '5': ("Pla contra l'atur, inversió pública, reducció de jornada i paralització de reconversions", 'empleo'),
    '6': ('Planificació, crèdit i comerç exterior per a la petita i mitjana empresa', 'innovacion'),
    '7': ('Poder adquisitiu, subsidi indefinit, 100 % en malaltia o accident i jubilació als 60 anys', 'empleo'),
    '8': ('Defensa del camp valencià, seguretat social agrària, preus garantits i segur agrícola', 'rural'),
    '9': ('Llei de cooperativisme democràtic front als intermediaris i multinacionals', 'rural'),
    '10': ('Servei Nacional de Salut de la Generalitat, centres comarcals i fiscalitat progressista', 'sanidad'),
    '11': ("Igualtat de sexes, llei contra les agressions a la dona i dret a l'avortament", 'social'),
    '12': ("Llibertat sexual i supressió de discriminacions legals sobre l'homosexualitat", 'justicia'),
    '13': ('Escola pública, laica, gratuïta i valenciana amb comités comarcals i municipals', 'educacion'),
    '14': ('Implantació de l’ensenyament en valencià en tots els àmbits educatius', 'educacion'),
    '15': ('Llei de normalització lingüística i canal de televisió en valencià de la Generalitat', 'identidad'),
    '16': ('Política cultural descentralitzada, editorial en valencià i col·laboració amb Catalunya i les Illes', 'identidad'),
    '17': ("Plans especials d'inversions de la Generalitat per a les comarques endarrerides", 'territorio'),
    '18': ("Retirada completa de l'OTAN, fi de les bases estrangeres i rebaixa militar", 'defensa'),
    '19': ('Informació completa i debat popular sobre el Mercat Comú', 'exterior'),
    '20': ('Ampliació de llibertats, drets humans i derogació de lleis restrictives', 'democracia'),
    '21': ("Potenciació de l'associacionisme, moviments socials i mobilització popular", 'democracia'),
}

CIFRAS = [
    ('7', '100 %', 'prestación por enfermedad o accidente', 'Prestación del 100 % en caso de enfermedad o accidente', 'el 100 % en cas de malaltia o accident'),
    ('7', '60', 'años', 'Jubilación voluntaria a los 60 años', 'la jubilació voluntària als 60 anys'),
]
DEROGA = {
    '20': 'Lleis restrictives de les llibertats',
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
    items: dict[str, tuple[int, str]] = {}
    for pagina, texto in parrafos:
        m = re.match(r'^(\d+)\.\s+(.*)$', texto)
        if m:
            items[m.group(1)] = (pagina, m.group(2))

    if sorted(items) != sorted(MEDIDAS_META):
        raise SystemExit(f'Desajuste de medidas: {set(items) ^ set(MEDIDAS_META)}')

    bloques, secciones, medidas = [], [], []
    numero = {str(i): i for i in range(1, 22)}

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
            for cita in frases_cifra:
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
                'plazo': None,
                'deroga': DEROGA.get(cod),
            })

    cifras = [{'valor': v, 'unidad': u, 'texto': t, 'contexto': ctx, 'medida': numero[c]}
              for c, v, u, t, ctx in CIFRAS]

    programa = {
        'notaMetodo': (
            'El folleto procede del Archivo General de la Universidad de Alicante (Fondo Archivo de la Democracia, '
            f'signatura {SIGNATURA}), que lo cedió a este sitio para publicarlo íntegro. Es un escaneo de cinco '
            'páginas sin capa de texto: el PDF de este sitio ({pdf}) conserva las cinco páginas e incorpora como '
            'capa de texto invisible una transcripción en valenciano revisada contra el escaneo. Cada uno de los '
            '21 puntos numerados es una propuesta ({n} propuestas en 4 bloques temáticos editoriales). Los títulos '
            'de las propuestas y las categorías principales son asignaciones editoriales; el texto original en '
            'valenciano se conserva íntegro.'
        ),
        'id': 'upv',
        'partido': 'Unitat del Poble Valencià',
        'siglas': 'UPV',
        'comunidad': 'Comunitat Valenciana',
        'coalicion': True,
        'color': '#f0861e',
        'colorClaro': '#fde2c4',
        'vacio': False,
        'programa': 'Defensa la nostra terra',
        'subtitulo': 'Punts del programa electoral de Unitat del Poble Valencià (EUPV, AEPV, PNPV) per a les Corts Valencianes de 1983',
        'elecciones': 'Elecciones a las Corts Valencianes · 8 de mayo de 1983',
        'pdf': '/programas/upv-programa-8m-1983.pdf',
        'fuentePdf': CATALOGO,
        'fuenteNoOficial': True,
        'pdfOriginal': '/programas/originales/upv-programa-8m-1983-ua-ad-dt-002-004-original.pdf',
        'logotipoAgradecimiento': {
            'imagen': '/agradecimientos/archivo-de-la-democracia.png',
            'nombre': 'Archivo de la Democracia — Universidad de Alicante',
        },
        'agradecimiento': (
            'Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la '
            'Democracia). Programa electoral Unitat del Poble Valencià. UPV. Archivo General de la Universidad de '
            f'Alicante. Fondo Archivo de la Democracia. {SIGNATURA}. Le agradecemos sinceramente su ayuda, que hace '
            'posible que cualquier persona pueda leer hoy este documento.'
        ),
        'paginas': len(doc),
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'El folleto no procede de la web de un partido: es el escaneo del Archivo General de la Universidad de '
            'Alicante, que lo cedió para publicarlo en este sitio. Su reutilización necesita la autorización del '
            'Archivo. «Descargar programa completo» ofrece la copia de lectura con texto buscable; «Escaneo original» '
            'ofrece el escaneo sin cambios.',
            'El folleto no lleva fecha impresa; se adscribe a las primeras elecciones a las Corts Valencianes del 8 '
            'de mayo de 1983 por el respaldo conjunto de EUPV, AEPV y PNPV y las referencias al Estatuto de 1982, al '
            'parlamento valenciano, a la Conselleria d’Educació y a la ley de normalización lingüística.',
        ],
        'presentacion': {'titulo': 'Punts del programa electoral', 'texto': ''},
        'cifras': cifras,
        'plazos': [],
        'ordenPlazos': [],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(programa, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'UPV 1983: {len(medidas)} propuestas, {len(bloques)} bloques -> {args.out}')


if __name__ == '__main__':
    main()
