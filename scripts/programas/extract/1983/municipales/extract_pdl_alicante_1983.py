"""Extrae el programa del Partido Demócrata Liberal (PDL) para las municipales del 8 de mayo de 1983 en Alicante.

El documento es un tríptico (dos hojas de tres paneles) del Archivo General de la Universidad de Alicante, Fondo
Archivo de la Democracia, signatura AD_801_019_002, que lo cedió a Electosfera en diciembre de 2026. El escaneo
original (dos hojas apaisadas en color, sin capa de texto) está sin cambios en `public/1983/municipales/programas/
originales/`. El PDF de este sitio tiene una página por panel, con la misma imagen, y una capa de texto invisible:

1. `python scripts/programas/split_panels.py <original> <paneles.pdf> --paneles 3 --orden 1.3,2.1,2.2,2.3,1.1,1.2`
2. `scripts/programas/ocr_pages.ps1 <carpeta con las páginas a 300 ppp>` (cajas de las líneas, en
   `scripts/data/1983/municipales/pdl-alicante-ocr.json`) y `python scripts/programas/ocr_text_layer.py
   <paneles.pdf> scripts/data/1983/municipales/pdl-alicante-ocr.json <transcripción> <salida> --conservar --dpi 300`.

El texto sale de la transcripción revisada a mano, `scripts/data/1983/municipales/pdl-alicante-transcripcion.txt`
(«## n» abre la página n del PDF de este sitio; una línea en blanco separa dos párrafos).

Páginas (paneles): 1 portada y «Principios generales»; 2-4 los paneles interiores: «Urbanismo, suelo y vivienda»,
«Seguridad ciudadana», «Tráfico y transportes» y «Educación, cultura y deporte»; 5-6 los paneles exteriores:
«Hacienda municipal, gestión, impuestos y patrimonio», «Medio ambiente, ecología y ordenación del territorio»,
«Sanidad» y «Comercio», que acaban con «Alicante, marzo 1983» y el pie de imprenta.

Propuestas: cada punto numerado «N.—» (los diez principios generales también) y, en «Comercio», que no numera, cada
uno de sus dos párrafos. Las letras a) … d) del punto 1 de «Urbanismo» son parte de ese punto. Un párrafo sin número
antes del primer punto de un apartado es su introducción.

Uso:
  python scripts/programas/extract_pdl_alicante_1983.py [pdf] [out] [--depurar <archivo>]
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
ELECCION = '1983/municipales'
DEFAULT_PDF = ROOT / f'public/{ELECCION}/programas/pdl-alicante-programa-8m-1983.pdf'
DEFAULT_OUT = ROOT / f'src/data/{ELECCION}/programas/pdl-alicante.json'
TRANSCRIPCION = ROOT / f'scripts/data/{ELECCION}/pdl-alicante-transcripcion.txt'
CATALOGO = 'https://a3w-ua.odilo.es/portalArchivo/seleccionopac?action=inicio&OP=OP999&usr=consulta&PT=PT000006'
SIGNATURA = 'AD_801_019_002'
PAGINAS = 6
TOTAL_MEDIDAS = 60

# Rótulo impreso → (código, título). En el orden del PDF de este sitio.
APARTADOS = [
    ('PRINCIPIOS GENERALES', 'pg', 'Principios generales'),
    ('URBANISMO, SUELO Y VIVIENDA', 'u', 'Urbanismo, suelo y vivienda'),
    ('SEGURIDAD CIUDADANA', 'sc', 'Seguridad ciudadana'),
    ('TRAFICO Y TRANSPORTES', 't', 'Tráfico y transportes'),
    ('EDUCACION, CULTURA Y DEPORTE', 'e', 'Educación, cultura y deporte'),
    ('HACIENDA MUNICIPAL, GESTION, IMPUESTOS Y PATRIMONIO', 'h', 'Hacienda municipal, gestión, impuestos y patrimonio'),
    ('MEDIO AMBIENTE, ECOLOGIA Y ORDENACION DEL TERRITORIO', 'ma', 'Medio ambiente, ecología y ordenación del territorio'),
    ('SANIDAD', 's', 'Sanidad'),
    ('COMERCIO', 'c', 'Comercio'),
]
# Líneas que no son del programa: la portada, el cierre y el pie de imprenta.
FUERA = {'PDL', 'ELECCIONES MUNICIPALES 1983', 'Partido Demócrata Liberal', 'los liberales', 'PROGRAMA',
         'Alicante, marzo 1983', 'Gráf. Hispania-Jerusalén, 2-Alicante'}

# Código → (título, categoría). La taxonomía no tiene una categoría de medio ambiente ni de urbanismo: las playas y
# el medio rural van a «Campo, mar y mundo rural», el planeamiento y las licencias a «Vivienda», el patrimonio
# histórico a «Lengua, cultura y memoria», y el comercio y el turismo a «Productividad e innovación».
MEDIDAS = {
    'pg1': ('Autonomía municipal, democracia directa y participación de los ciudadanos', 'democracia'),
    'pg2': ('Honestidad y lucha contra la corrupción y la burocracia', 'democracia'),
    'pg3': ('Limitar los impuestos o su crecimiento', 'fiscalidad'),
    'pg4': ('Crear riqueza y optimizar la gestión municipal', 'administracion'),
    'pg5': ('Contra la paralización de la actividad comercial, industrial y agraria', 'innovacion'),
    'pg6': ('La felicidad del individuo, según sus demandas expresas', 'social'),
    'pg7': ('Dejar en manos de la iniciativa privada lo que no requiera acción comunitaria', 'administracion'),
    'pg8': ('Apoyar a peñas, asociaciones y colegios', 'democracia'),
    'pg9': ('La educación y la cultura, primordiales', 'educacion'),
    'pg10': ('Una vía de progreso con igualdad de oportunidades', 'social'),
    'u1': ('Revisar el Plan General de Ordenación Urbana', 'vivienda'),
    'u2': ('Una planificación viaria total y la Vía Parque', 'infraestructuras'),
    'u3': ('Agilizar la gestión urbanística', 'vivienda'),
    'u4': ('Más dotaciones urbanísticas en los barrios', 'infraestructuras'),
    'u5': ('Zonas de recreo en los castillos de Santa Bárbara y San Fernando', 'identidad'),
    'u6': ('Reconsiderar los planes especiales del casco antiguo y de los edificios protegibles', 'identidad'),
    'u7': ('Agilizar las licencias de obras y las cédulas urbanísticas', 'vivienda'),
    'u8': ('Reformar las infraestructuras contra las inundaciones y los vertidos al mar', 'infraestructuras'),
    'u9': ('Un puerto deportivo para potenciar el turismo', 'innovacion'),
    'u10': ('Una ciudad que integre a los ciudadanos y fomente la iniciativa privada', 'vivienda'),
    'sc1': ('Mantener la Brigada de Servicios Especiales', 'seguridad'),
    'sc2': ('Mejorar las dotaciones del parque de bomberos', 'emergencias'),
    'sc3': ('Estudiar el restablecimiento de los vigilantes nocturnos', 'seguridad'),
    'sc4': ('Retenes de la Policía Municipal en los barrios y en las playas', 'seguridad'),
    'sc5': ('Más alumbrado público', 'seguridad'),
    't1': ('Descongestionar el tráfico del casco urbano con la Vía Parque', 'infraestructuras'),
    't2': ('Mejorar el transporte colectivo con la iniciativa privada', 'infraestructuras'),
    't3': ('Continuar la autopista hasta Murcia', 'infraestructuras'),
    't4': ('Desarrollar el Puerto y defender el patrimonio costero', 'infraestructuras'),
    't5': ('Que el ferrocarril no sea una barrera para la ciudad', 'infraestructuras'),
    't6': ('Un plan de aparcamientos públicos de iniciativa privada', 'infraestructuras'),
    't7': ('Una Policía Municipal más preventiva en la circulación', 'seguridad'),
    't8': ('La grúa municipal, solo cuando se impida la circulación', 'administracion'),
    'e1': ('Escolarización total de los 4 a los 14 años', 'educacion'),
    'e2': ('Nuevos centros culturales, bibliotecas, gimnasios y guarderías', 'identidad'),
    'e3': ('Conservar los monumentos públicos', 'identidad'),
    'e4': ('Un Palacio de Congresos y Exposiciones y un Parque de Atracciones', 'innovacion'),
    'e5': ('Más teatro, cine, música y conferencias', 'identidad'),
    'e6': ('Impulsar las fiestas populares y las romerías', 'identidad'),
    'e7': ('Unidades especiales para integrar a los niños en las escuelas', 'educacion'),
    'e8': ('Mejorar la formación de los socialmente menos favorecidos', 'educacion'),
    'h1': ('Evitar el incremento impositivo', 'fiscalidad'),
    'h2': ('Simplificar el esquema impositivo', 'fiscalidad'),
    'h3': ('Una justa distribución de los impuestos suntuarios', 'fiscalidad'),
    'h4': ('Frenar la contratación masiva de personal en el Ayuntamiento', 'administracion'),
    'h5': ('Frenar el incremento de la imposición directa', 'fiscalidad'),
    'h6': ('Frenar el endeudamiento municipal', 'administracion'),
    'h7': ('Una política fiscal que evite pasivos agobiantes', 'administracion'),
    'h8': ('Acabar con la corrupción, el despilfarro y la burocracia', 'democracia'),
    'ma1': ('Conservar el medio rural e impedir urbanizaciones fuera del planeamiento', 'rural'),
    'ma2': ('Un Plan Especial de ordenación de playas y costas', 'rural'),
    'ma3': ('Coordinar la planificación de los municipios de la comarca', 'administracion'),
    'ma4': ('Actividades escolares para conocer la naturaleza', 'educacion'),
    's1': ('Potenciar los servicios de urgencia de la Casa de Socorro', 'sanidad'),
    's2': ('Más eficacia en la Beneficencia Municipal', 'sanidad'),
    's3': ('Intensificar la inspección de alimentos, aguas y playas', 'sanidad'),
    's4': ('Hacer cumplir la normativa sobre ruidos y actividades molestas', 'sanidad'),
    's5': ('Campañas de vacunación y de examen médico en las escuelas', 'sanidad'),
    'c1': ('Potenciar el comercio tradicional y los Mercados Municipales, y controlar la venta ambulante', 'innovacion'),
    'c2': ('Retirar los puestos de venta ambulante del Paseo de la Explanada', 'innovacion'),
}

# Solo los compromisos cuantificados: (código, valor, unidad, texto, cita literal de la medida).
CIFRAS = [
    ('e1', '4-14', 'años', 'Edades de la escolarización total', 'entre 4 y 14 años'),
]
PLAZOS = [
    ('c2', 'Inmediata', 'la inmediata desaparición de los puestos de venta ambulante'),
]
ORDEN_PLAZOS = ['Inmediata']
DEROGA: dict[str, str] = {}
TERRITORIOS = dict(EXTRA_TERRITORIOS)
TERRITORIOS.update({'Región de Murcia': r'\bMurcia\b'})

# Expresiones que las palabras clave leen mal: «Comunidades Autónomas» no son autónomos, y el «patrimonio costero»
# no es el impuesto de patrimonio.
FALSOS = [r'Comunidades Aut[oó]nomas', r'patrimonio costero']


def leer_transcripcion(path: Path) -> list[tuple[int, str]]:
    """Las líneas con su página; '' marca un cambio de párrafo."""
    lineas: list[tuple[int, str]] = []
    pagina = 0
    for bruta in path.read_text(encoding='utf-8').splitlines():
        marca = re.fullmatch(r'## (\d+)', bruta.strip())
        if marca:
            pagina = int(marca.group(1))
            lineas.append((pagina, ''))
            continue
        if bruta.startswith('#'):
            continue
        lineas.append((pagina, bruta.strip()))
    return lineas


def unir(lineas: list[str]) -> str:
    """Une las líneas impresas de un párrafo: una palabra cortada con guion al final de línea va junta."""
    texto = ''
    for linea in lineas:
        if re.search(r'[A-Za-zÁÉÍÓÚÑáéíóúñ]-$', texto):
            texto = texto[:-1] + linea
        else:
            texto = f'{texto} {linea}' if texto else linea
    return re.sub(r' {2,}', ' ', texto)


def parrafos(lineas: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Los párrafos con la página de su primera línea. En este tríptico ningún párrafo pasa de un panel a otro."""
    salida: list[tuple[int, list[str]]] = []
    actual: list[str] = []
    pagina_actual = 0
    for pagina, texto in lineas + [(0, '')]:
        if texto:
            if not actual:
                pagina_actual = pagina
            actual.append(texto)
        elif actual:
            salida.append((pagina_actual, actual))
            actual = []
    return [(p, unir(l)) for p, l in salida]


def trocear(lineas: list[tuple[int, str]]) -> dict[str, dict]:
    """Los apartados por código: título, página, introducción y medidas (código → (página, texto))."""
    rotulos = {impreso: (codigo, titulo) for impreso, codigo, titulo in APARTADOS}
    apartados: dict[str, dict] = {}
    actual = None
    for pagina, texto in parrafos([(p, t) for p, t in lineas if t not in FUERA]):
        if texto in rotulos:
            codigo, titulo = rotulos[texto]
            actual = apartados[codigo] = {'titulo': titulo, 'pagina': pagina, 'intro': [], 'medidas': {}}
            continue
        if actual is None:
            raise SystemExit(f'Párrafo antes del primer apartado: {texto[:60]!r}')
        prefijo = next(c for _, c, t in APARTADOS if t == actual['titulo'])
        numero = re.match(r'(\d+)\.—', texto)
        letra = re.match(r'[a-d]\) ', texto)
        if numero:
            actual['medidas'][f'{prefijo}{numero.group(1)}'] = (pagina, texto[numero.end():])
        elif letra and actual['medidas']:
            ultimo = list(actual['medidas'])[-1]
            pag, previo = actual['medidas'][ultimo]
            actual['medidas'][ultimo] = (pag, f'{previo}\n\n{texto}')
        elif prefijo == 'c':
            actual['medidas'][f'c{len(actual["medidas"]) + 1}'] = (pagina, texto)
        elif not actual['medidas']:
            actual['intro'].append(texto)
        else:
            raise SystemExit(f'Párrafo sin número después de las medidas de {actual["titulo"]}: {texto[:60]!r}')
    return apartados


def coincidencias(texto: str, patrones: dict[str, str]) -> list[str]:
    for falso in FALSOS:
        texto = re.sub(falso, ' ', texto, flags=re.IGNORECASE)
    return [nombre for nombre, patron in patrones.items() if re.search(patron, texto, re.IGNORECASE)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('pdf', nargs='?', type=Path, default=DEFAULT_PDF)
    parser.add_argument('out', nargs='?', type=Path, default=DEFAULT_OUT)
    parser.add_argument('--depurar', type=Path)
    args = parser.parse_args()

    documento = fitz.open(args.pdf)
    if len(documento) != PAGINAS:
        raise SystemExit(f'El PDF tiene {len(documento)} páginas y se esperaban {PAGINAS}')

    apartados = trocear(leer_transcripcion(TRANSCRIPCION))
    if [c for _, c, _ in APARTADOS] != list(apartados):
        raise SystemExit(f'Los apartados no son los esperados: {list(apartados)}')
    orden = [codigo for apartado in apartados.values() for codigo in apartado['medidas']]
    if sorted(orden) != sorted(MEDIDAS):
        raise SystemExit(f'Las medidas no cuadran: {sorted(set(orden) ^ set(MEDIDAS))}')
    if len(orden) != TOTAL_MEDIDAS:
        raise SystemExit(f'Hay {len(orden)} medidas y se esperaban {TOTAL_MEDIDAS}')

    bloques, secciones, medidas = [], [], []
    numero = {codigo: n for n, codigo in enumerate(orden, start=1)}
    for b, (codigo_apartado, apartado) in enumerate(apartados.items(), start=1):
        # Una introducción que solo anuncia la lista («El PDL propugna:») no aporta nada a la ficha.
        intro = [p for p in apartado['intro'] if not (p.endswith(':') and len(p) < 40)]
        bloques.append({'id': b, 'titulo': apartado['titulo'], 'lema': '', 'cita': '', 'intro': '',
                        'pagina': apartado['pagina']})
        secciones.append({'id': f'{b}.1', 'bloque': b, 'titulo': apartado['titulo'], 'tituloFrase': apartado['titulo'],
                          'intro': '\n\n'.join(intro), 'pagina': apartado['pagina'], 'subapartados': []})
        for codigo, (pagina, texto) in apartado['medidas'].items():
            titulo, categoria = MEDIDAS[codigo]
            frases_cifra = [c[4] for c in CIFRAS if c[0] == codigo]
            plazo = next((p[1] for p in PLAZOS if p[0] == codigo), None)
            for cita in frases_cifra + [p[2] for p in PLAZOS if p[0] == codigo]:
                if cita not in texto:
                    raise SystemExit(f'La cita {cita!r} no está en la medida {codigo}')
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
                'territorios': coincidencias(completo, TERRITORIOS),
                'cifras': frases_cifra,
                'plazo': plazo,
                'deroga': DEROGA.get(codigo),
            })

    cifras = [{'valor': valor, 'unidad': unidad, 'texto': texto, 'contexto': cita, 'medida': numero[codigo]}
              for codigo, valor, unidad, texto, cita in CIFRAS]
    plazos = [{'plazo': plazo, 'texto': cita, 'medida': numero[codigo]} for codigo, plazo, cita in PLAZOS]
    for bloque in bloques:
        if not any(m['bloque'] == bloque['id'] for m in medidas):
            raise SystemExit(f'El bloque {bloque["id"]} no tiene medidas')

    programa = {
        'notaMetodo': (
            'El tríptico procede del Archivo General de la Universidad de Alicante (Fondo Archivo de la Democracia, '
            f'signatura {SIGNATURA}), que lo cedió a este sitio para publicarlo íntegro. Es un escaneo sin capa de '
            'texto: el PDF de este sitio ({pdf}) tiene una página por cada panel del tríptico, con la misma imagen, y '
            'lleva como capa de texto invisible una transcripción revisada a mano contra el escaneo, que conserva las '
            'mayúsculas y la errata del impreso. Las páginas siguen el orden de lectura: la portada con los '
            '«Principios generales», los tres paneles interiores y los dos exteriores, que acaban con «Alicante, '
            'marzo 1983». Aquí cada punto numerado es una propuesta, también los diez principios generales, y en '
            '«Comercio», que no numera, cada uno de sus dos párrafos: {n} propuestas en total, numeradas en el orden '
            'del PDF. Los puntos no tienen título propio: el título es una frase corta con sus palabras. La categoría '
            'principal de cada propuesta es una asignación editorial; la taxonomía no tiene una categoría de medio '
            'ambiente ni de urbanismo. Los colectivos, las palancas y los territorios se detectan con palabras clave, '
            'por eso son una aproximación. El número de página enlaza con el PDF.'
        ),
        'id': 'pdl-alicante',
        'partido': 'Partido Demócrata Liberal (Alicante)',
        'siglas': 'PDL',
        'comunidad': 'Comunidad Valenciana',
        'color': '#4d5a8e',
        'colorClaro': '#c9cde2',
        'vacio': False,
        'programa': 'Programa. Elecciones municipales 1983',
        'subtitulo': 'Programa del Partido Demócrata Liberal para las elecciones municipales de 1983 en la ciudad de '
                     'Alicante',
        'elecciones': 'Elecciones municipales · 8 de mayo de 1983',
        'pdf': '/programas/pdl-alicante-programa-8m-1983.pdf',
        'fuentePdf': CATALOGO,
        'fuenteNoOficial': True,
        'pdfOriginal': '/programas/originales/pdl-alicante-programa-8m-1983-ua-ad-801-019-002-original.pdf',
        'logotipoAgradecimiento': {
            'imagen': '/agradecimientos/archivo-de-la-democracia.png',
            'nombre': 'Archivo de la Democracia — Universidad de Alicante',
        },
        'agradecimiento': (
            'Documento cedido por el Archivo General Universitario de la Universidad de Alicante (Fondo Archivo de la '
            'Democracia). Tríptico con el programa del Partido Demócrata Liberal (PDL) para las elecciones '
            'municipales de 1983 de la ciudad de Alicante. Archivo General de la Universidad de Alicante. Fondo '
            f'Archivo de la Democracia. {SIGNATURA}. Le agradecemos sinceramente su ayuda, que hace posible que '
            'cualquier persona pueda leer hoy este documento.'
        ),
        'paginas': len(documento),
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'El tríptico no viene de la web de un partido: es el escaneo del Archivo General de la Universidad de Alicante, que lo cedió para '
            'publicarlo en este sitio. Su reutilización necesita la autorización del Archivo. El botón «Descargar '
            'programa completo» da una copia con un panel por página y texto que se puede buscar; «Escaneo '
            'original» da el escaneo sin cambios, con las dos hojas del tríptico.',
            'El tríptico está firmado en «Alicante, marzo 1983» y no da un día; por eso la ficha no tiene fecha del '
            'documento. La marca manuscrita de la portada es la signatura del archivo.',
            'La transcripción conserva las mayúsculas del impreso y su errata «bibliotecas. gimnasios». «VIA '
            'PARQUE» tiene los tipos gastados en el escaneo y se puede leer «VIA FARQUE».',
            'La taxonomía no tiene una categoría de medio ambiente ni de urbanismo: el medio rural y las playas van '
            'a «Campo, mar y mundo rural», el planeamiento y las licencias a «Vivienda», el patrimonio histórico a '
            '«Lengua, cultura y memoria», y el comercio y el turismo a «Productividad e innovación».',
        ],
        'presentacion': {'titulo': 'Programa', 'texto': ''},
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
    print(f'PDL Alicante 1983: {len(medidas)} propuestas, {len(bloques)} bloques -> {args.out}')

    if args.depurar:
        with open(args.depurar, 'w', encoding='utf-8') as f:
            for m in medidas:
                codigo = orden[m['n'] - 1]
                f.write(f"#{m['n']} [{codigo}] p.{m['pagina']} {m['categoria']} | {m['titulo']}\n"
                        f"  colectivos={m['colectivos']} palancas={m['palancas']} territorios={m['territorios']}\n"
                        f"  cifras={m['cifras']} plazo={m['plazo']} deroga={m['deroga']}\n{m['texto']}\n\n")


if __name__ == '__main__':
    main()
