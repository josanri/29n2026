"""Extrae el programa del Centro Democrático y Social (CDS) para las generales del 29 de octubre de 1989.

El documento es el folleto «Programa electoral. Elecciones generales, octubre 1989» (92 páginas impresas a dos
columnas). El escaneo es de la Biblioteca del Centro de Estudios Políticos y Constitucionales (CEPC), signatura
PE 000109, que lo envió a este sitio en diciembre de 2026: 48 pliegos (dos páginas por imagen) con una capa de texto
del escáner que pierde muchas tildes.

La copia de consulta tiene 90 páginas y se prepara así:

1. Cada pliego se pasa a una imagen de 300 ppp y `python scripts/programas/split_spreads.py <pliegos.pdf>
   <paginas.pdf> <carpeta> --dpi 300` lo corta por el lomo (las páginas en blanco no entran). La cubierta, la
   guarda con la etiqueta de la biblioteca y la portada van en color (JPEG); la contracubierta va al final.
2. Tesseract 5.4 (`-l spa --psm 3`, modelo de tessdata_best) lee cada página. La transcripción
   (`scripts/data/1989/generales/cds-transcripcion.txt`) es su texto con correcciones automáticas y a mano.
3. `python scripts/programas/ocr_text_layer.py <paginas.pdf> scripts/data/1989/generales/cds-ocr.json
   <transcripción> <salida> --conservar --dpi 300` añade la capa de texto con las cajas de línea de Tesseract.

Estructura (páginas del PDF):
  1-9    Cubierta, guarda, portada e índice.
  10-56  Primera parte, «Una política de crecimiento económico, creación de empleo y solidaridad social»:
         I Introducción, II Programa económico (6 apartados), III Las grandes prioridades para la legislatura
         (8 apartados, cada uno con sus letras A, B…) y IV Políticas sectoriales y de bienestar social (8 apartados).
  57-73  Segunda parte, «La revitalización de las instituciones democráticas y de las libertades»: capítulos I a IX.
  74-89  Tercera parte, «Una política exterior, de paz y de seguridad, al servicio del interés nacional»: I a X.
  90     Contracubierta.

Bloques: cada capítulo en números romanos, salvo el III de la primera parte, que se parte en sus ocho apartados
(Educación, Sanidad…). Apartados: los títulos «1.» de los capítulos de la primera parte, o los títulos «A)» (o «a)»,
si el bloque no tiene «A)») de los demás. Propuestas: cada punto de una lista (raya, número o letra) y cada párrafo
en prosa que propone algo (con «CDS propone», «propugna»… o un verbo en futuro como «se creará»). No cuentan los
puntos que hacen balance del Gobierno («Ha bloqueado…», «Se ha…»), ni los que abren una sublista (acaban en «:»).

Uso:
  python scripts/programas/extract_cds_1989.py [out] [--depurar <archivo>]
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
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_ucd_comun import COLECTIVOS, ROOT, TERRITORIOS, coincidencias  # noqa: E402
from extract_2023_common import EXTRA_PALANCAS  # noqa: E402

DEFAULT_OUT = ROOT / 'src/data/1989/generales/programas/cds.json'
TRANSCRIPCION = ROOT / 'scripts/data/1989/generales/cds-transcripcion.txt'
PAGINAS = 90
ROMANOS = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
PARTES = {'PRIMERA PARTE': 1, 'SEGUNDA PARTE': 2, 'TERCERA PARTE': 3}

# Título y categoría por defecto de cada bloque: (parte, capítulo, apartado de la primera parte o None).
BLOQUES: list[tuple[tuple, str, str]] = [
    ((1, 'I', None), 'Introducción: el Estado de Bienestar', 'social'),
    ((1, 'II', None), 'Programa económico', 'fiscalidad'),
    ((1, 'III', 1), 'Planteamiento: servicios públicos esenciales', 'administracion'),
    ((1, 'III', 2), 'Educación', 'educacion'),
    ((1, 'III', 3), 'Investigación, ciencia, tecnología e industria', 'innovacion'),
    ((1, 'III', 4), 'Sanidad', 'sanidad'),
    ((1, 'III', 5), 'Infraestructuras y vivienda', 'infraestructuras'),
    ((1, 'III', 6), 'Seguridad Social', 'social'),
    ((1, 'III', 7), 'Medio ambiente', 'energia'),
    ((1, 'III', 8), 'Redistribución espacial de la riqueza', 'territorio'),
    ((1, 'IV', None), 'Políticas sectoriales y de bienestar social', 'social'),
    ((2, 'I', None), 'La democracia bajo el Gobierno del PSOE', 'democracia'),
    ((2, 'II', None), 'El Parlamento, centro de la vida política', 'democracia'),
    ((2, 'III', None), 'Radiotelevisión pública y televisiones privadas', 'democracia'),
    ((2, 'IV', None), 'Poder Judicial y Administración de Justicia', 'justicia'),
    ((2, 'V', None), 'Seguridad ciudadana y reforma policial', 'seguridad'),
    ((2, 'VI', None), 'Una Administración pública profesional', 'administracion'),
    ((2, 'VII', None), 'Transparencia del gasto público', 'administracion'),
    ((2, 'VIII', None), 'Estado de las Autonomías', 'territorio'),
    ((2, 'IX', None), 'Desarrollo de los derechos y libertades', 'democracia'),
    ((3, 'I', None), 'Un nuevo modo de defender el interés nacional', 'exterior'),
    ((3, 'II', None), 'Continuidad y cambio en la política exterior', 'exterior'),
    ((3, 'III', None), 'La política exterior ante la situación internacional', 'exterior'),
    ((3, 'IV', None), 'Política de paz y seguridad', 'defensa'),
    ((3, 'V', None), 'España en la Comunidad Europea', 'exterior'),
    ((3, 'VI', None), 'Los problemas tradicionales de España', 'exterior'),
    ((3, 'VII', None), 'Cooperación bilateral', 'exterior'),
    ((3, 'VIII', None), 'Ante otros conflictos', 'exterior'),
    ((3, 'IX', None), 'Reforma del Servicio Exterior', 'exterior'),
    ((3, 'X', None), 'Defensa nacional', 'defensa'),
]

# Categoría por palabras clave, antes que la del bloque. El orden importa: la primera que coincide gana.
REGLAS_CATEGORIA = [
    ('vivienda', r'\bvivienda'),
    ('fiscalidad', r'(?-i:\bIRPF\b|\bIVA\b)|\bimpuest|\bimpositiv|\btribut|\bfiscal|\bfraude fiscal|\bdesgrava|\bdeducci'),
    ('empleo', r'\bempleo\b|\bparo\b|\baprendizaje|\bhuelga|\baccidentes de trabajo|\beconomía social|\bsalari|\blaboral|\bdesemplead|\bsindicat|\bnegociación colectiva|\bcontrat(?:o|os|ación) (?:de trabajo|laboral)|\bmercado de trabajo|\bpymes?\b|\bpequeña y mediana'),
    ('social', r'\bpensi(?:ón|ones)\b|\bjubilaci|\bSeguridad Social\b|\bminusválid|\bServicios Sociales|\bmarginaci|\bpobreza'),
    ('sanidad', r'\bsanitari|\bhospital|\bmédic|\bsalud\b|\bdroga|(?-i:\bSIDA\b)|\bmedicamento'),
    ('educacion', r'\bUniversidad|\buniversitari|\bescuela|\benseñanza|\beducati|\bprofesorado|\bbecas?\b|\bformación profesional'),
    ('innovacion', r'(?-i:\bI\+D\b)|\binvestigaci[óo]n científica|\binnovaci|\btecnológic|\bindustri|\bcomercio\b|\bturismo|\bconsumidor'),
    ('energia', r'\bmedio ambiente|\bmedioambient|\becológic|\bcontaminaci|\bresiduos|\bbosques?\b|\bforestal|\benergía|\beléctric|\bnuclear'),
    ('rural', r'\bagricultur|\bagrari|\bganad|\bpesca\b|\bpesquer|\bregadío|\bmundo rural'),
    ('infraestructuras', r'\bcarretera|\bferrocarril|\bRENFE\b|\baeropuert|\bpuertos?\b|\btransporte|\bhidráulic|\bembalse|\bcomunicaciones'),
    ('familia', r'\bfamilia|\binfancia|\bniños\b|\bguarderías?'),
    ('identidad', r'\bcultura\b|\bcultural|\bpatrimonio histórico|\bbibliotecas?\b|\bdeporte|\blenguas?\b'),
    ('seguridad', r'\bpolicía|\bpolicial|\bGuardia Civil|\bterroris|\bseguridad ciudadana|\bdelincuen'),
    ('justicia', r'\bjudicial|\bjueces|\btribunales|\bJusticia\b|\bproceso penal|\bCódigo Penal|\bprisi'),
    ('defensa', r'\bFuerzas Armadas|\bservicio militar|(?-i:\bOTAN\b)|\bAlianza Atlántica|\bmilitar'),
    ('territorio', r'\bComunidades Autónomas|\bautonómic|\bAyuntamientos|\bcorporaciones locales|\bEstatutos? de Autonomía'),
    ('exterior', r'\bComunidad Europea|(?-i:\bCEE?\b)|\bpolítica exterior|\bIberoamérica|\bdiplomátic'),
    ('democracia', r'\bParlamento|(?-i:\bCortes\b)|\bCongreso\b|\bLey Electoral|\btelevisi|(?-i:\bRTVE\b)|\bTribunal de Cuentas'),
]
# Bloques donde la categoría del bloque manda sobre las palabras clave (la política exterior menciona la CE,
# la industria o la pesca, pero es política exterior).
BLOQUE_MANDA = {'exterior', 'defensa', 'democracia', 'justicia', 'seguridad'}

PROPONE = re.compile(
    r'\bCDS\s+(?:se\s+)?(?:propone|propondrá|propugna|propugnará|defiende|defenderá|defiende|impulsará|promoverá|'
    r'exige|exigirá|plantea|planteará|pretende|se compromete|apoyará|apoya|reclama|establecerá|considera '
    r'(?:necesari|imprescindible|urgente|convenient|preciso)|entiende que (?:es|resulta) (?:necesari|convenient|'
    r'preciso|imprescindible)|estima|asume el compromiso|llevará|creará|presentará|aboga)|'
    r'\b(?:[Ss]e|[Ss]erá)\s+(?:creará|crearán|establecerá|establecerán|promoverá|promoverán|impulsará|impulsarán|'
    r'fomentará|fomentarán|potenciará|potenciarán|elaborará|elaborarán|reformará|reformarán|promulgará|promulgarán|'
    r'garantizará|garantizarán|dotará|dotarán|construirán|construirá|suprimirá|suprimirán|ampliará|ampliarán|'
    r'aprobará|aprobarán|regulará|regularán|reducirá|reducirán|incrementará|incrementarán|favorecerá|favorecerán|'
    r'modificará|modificarán|adoptará|adoptarán|mantendrá|mantendrán|procederá|desarrollará|desarrollarán|'
    r'propondrá|implantará|implantarán|destinará|destinarán|dedicará|aplicará|aplicarán|revisará|revisarán|'
    r'atribuirá|reservará|adaptará|adaptarán|organizará|considerarán|redefinirá|definirán|perfilarán|'
    r'contribuirá|unificará|transferirán|transferirá|exigirá|arrendarán|pondrá|pondrán)\b',
)
DIAGNOSTICO = re.compile(r'^(?:Se ha|Se han|Ha |Han |Hay |Existe|No ha |No se ha)')
MARCA = re.compile(r'^(?:— |[a-h]\) |\d{1,2}\.º? |\d{1,2}\.º)')


@dataclass
class Apartado:
    bloque: int
    titulo: str
    pagina: int
    parrafos: list[tuple[int, str, bool]] = field(default_factory=list)  # (página, texto, es punto de lista)


def leer() -> list[tuple[int, str]]:
    lineas: list[tuple[int, str]] = []
    pagina = 0
    for bruta in TRANSCRIPCION.read_text(encoding='utf-8').splitlines():
        texto = bruta.strip()
        marca = re.fullmatch(r'## (\d+)', texto)
        if marca:
            pagina = int(marca.group(1))
            continue
        if texto.startswith('# ') or re.fullmatch(r'\d{1,3}', texto):
            continue
        lineas.append((pagina, texto))
    return lineas


def unir(partes: list[str]) -> str:
    texto = ''
    for linea in partes:
        linea = re.sub(r'^—\s+', '– ', linea)
        if re.search(r'[A-Za-zÁÉÍÓÚÑáéíóúñ]-$', texto) and not re.match(r'[A-ZÁÉÍÓÚ]', linea):
            texto = texto[:-1] + linea
        else:
            texto = f'{texto} {linea}' if texto else linea
    texto = re.sub(r' {2,}', ' ', texto)
    texto = re.sub(r'\s+([,;:.)])', r'\1', texto)
    texto = re.sub(r'«\s+', '«', texto)
    return texto.strip()


def parrafos(lineas: list[tuple[int, str]]) -> list[tuple[int, list[str]]]:
    """Los párrafos: una línea en blanco, una marca de lista o un título abren uno nuevo."""
    out: list[tuple[int, list[str]]] = []
    nuevo = True
    for pagina, texto in lineas:
        if not texto:
            nuevo = True
            continue
        titulo = es_mayusculas(texto)
        previo = out[-1][1][-1] if out else ''
        previo_titulo = bool(out) and es_mayusculas(previo)
        # Un salto de columna o de página no corta un párrafo: la línea anterior acaba en guion, o esta empieza
        # en minúscula.
        cabeza = out[-1][1][0] if out else ''
        es_cabecera = bool(re.match(r'^(?:[A-H]\)|[IVX]+\.|\d\.) ', cabeza)) or (
            len(out[-1][1]) == 1 and len(cabeza) < 70 and re.match(r'^[a-h]\) ', cabeza)) if out else True
        sigue = bool(out) and not titulo and not previo_titulo and not MARCA.match(texto) and (
            previo.endswith('-') or re.match(r'[a-záéíóúñ]', texto)
            or (re.search(r'[a-záéíóúñ,]$', previo) and not es_cabecera and not re.match(r'^[A-H]\) ', texto)
                and not (es_letra_corta(' '.join(out[-1][1])) and re.match(r'[A-ZÁÉÍÓÚ]', texto))))
        # Tras el título «A) …», una línea que empieza en mayúscula ya es el texto del apartado.
        tras_titulo = bool(re.match(r'^[A-H]\) [A-ZÁÉÍÓÚ]', previo)) and not previo.endswith(('-', ',')) \
            and len(out[-1][1]) == 1 and re.match(r'[A-ZÁÉÍÓÚ¿«]', texto)
        if not sigue and (nuevo or MARCA.match(texto) or titulo != previo_titulo or tras_titulo):
            out.append((pagina, []))
        nuevo = False
        out[-1][1].append(texto)
    return out


def es_letra_corta(texto: str) -> bool:
    """«b) Norte de Africa: Magreb y Sahara Occidental»: un título con letra, corto y sin punto final."""
    return bool(re.match(r'^[a-h]\) ', texto)) and len(texto) < 70 and not texto.endswith(('.', ';', ',', ':', '-'))


def es_mayusculas(texto: str) -> bool:
    letras = re.sub(r'[^A-Za-zÁÉÍÓÚÑáéíóúñ]', '', texto)
    return len(letras) >= 3 and letras.upper() == letras


def titulo_bonito(texto: str) -> str:
    """«EDUCACION» → «Educación»: frase con mayúscula inicial y siglas en mayúsculas."""
    texto = re.sub(r'^(?:[IVX]+|\d+)\.\s*', '', texto).strip(' .:')
    siglas = {'CDS', 'PSOE', 'CE', 'EFE', 'I+D', 'URSS', 'FAS', 'II'}
    palabras = []
    for k, p in enumerate(texto.lower().split()):
        limpia = p.upper().strip(',.:;')
        if limpia in siglas:
            p = p.upper()
        palabras.append(p)
    frase = ' '.join(palabras)
    acentos = {'politica': 'política', 'economica': 'económica', 'economico': 'económico', 'educacion': 'educación',
               'investigacion': 'investigación', 'tecnologia': 'tecnología', 'proteccion': 'protección',
               'redistribucion': 'redistribución', 'ganaderia': 'ganadería', 'introduccion': 'introducción',
               'asignacion': 'asignación', 'produccion': 'producción', 'creacion': 'creación', 'publico': 'público',
               'publica': 'pública', 'publicos': 'públicos', 'publicas': 'públicas', 'basicas': 'básicas',
               'energia': 'energía', 'informacion': 'información', 'radiotelevision': 'radiotelevisión',
               'administracion': 'administración', 'recuperacion': 'recuperación', 'policial': 'policial',
               'profesionalizacion': 'profesionalización', 'construccion': 'construcción', 'posicion': 'posición',
               'relacion': 'relación', 'situacion': 'situación', 'autonomias': 'autonomías', 'autonomia': 'autonomía',
               'españa': 'España', 'economia': 'economía', 'politicas': 'políticas', 'orientacion': 'orientación',
               'potenciacion': 'potenciación', 'flexibilizacion': 'flexibilización', 'estado': 'Estado', 'europea': 'Europea', 'comunidad': 'Comunidad', 'mujer': 'mujer',
               'interes': 'interés', 'revitalizacion': 'revitalización', 'democraticas': 'democráticas',
               'transparencia': 'transparencia', 'judicial': 'Judicial', 'parlamento': 'Parlamento',
               'efe': 'EFE', 'television': 'televisión', 'iberoamerica': 'Iberoamérica', 'america': 'América'}
    frase = ' '.join(acentos.get(p.strip(',.:;'), p.strip(',.:;')) + p[len(p.rstrip(',.:;')):] for p in frase.split())
    return frase[:1].upper() + frase[1:]


def trocear(lineas: list[tuple[int, str]]) -> list[Apartado]:
    """Los apartados del programa, de la primera parte a la contracubierta."""
    inicio = next(k for k, (p, t) in enumerate(lineas) if t == 'PRIMERA PARTE' and p >= 10)
    claves = {clave: k + 1 for k, (clave, _, _) in enumerate(BLOQUES)}
    apartados: list[Apartado] = []
    parte, capitulo, numero = 0, None, None
    bloque = 0
    for pagina, partes in parrafos(lineas[inicio:]):
        texto = unir(partes)
        primera = partes[0]
        if primera in PARTES:
            parte = PARTES[primera]
            capitulo = numero = None
            continue
        if es_mayusculas(texto) and not capitulo and parte and not re.match(r'^[IVX]+\. ', primera):
            continue  # título de la parte
        m = re.match(r'^([IVX]+)\. (.+)', primera)
        if m and es_mayusculas(texto) and m.group(1) in ROMANOS:
            capitulo, numero = m.group(1), None
            clave = (parte, capitulo, None)
            if clave in claves:
                bloque = claves[clave]
                apartados.append(Apartado(bloque, '', pagina))
            continue
        m = re.match(r'^(\d)\. (.+)', primera)
        if m and es_mayusculas(texto) and parte == 1:
            numero = int(m.group(1))
            titulo = titulo_bonito(texto)
            if (1, capitulo, numero) in claves:
                bloque = claves[(1, capitulo, numero)]
                apartados.append(Apartado(bloque, '', pagina))
            else:
                apartados.append(Apartado(bloque, titulo, pagina))
            continue
        if es_mayusculas(texto) and len(texto) < 120 and apartados and not apartados[-1].parrafos:
            continue  # segunda línea de un título
        m = re.match(r'^([A-H])\) (.+)', texto)
        if m and len(texto) < 110 and not texto.endswith(('.', ';', ',')) and not re.search(r'[.;] ', texto):
            titulo = m.group(2).strip(' ”"\'.:')
            apartados.append(Apartado(bloque, titulo[:1].upper() + titulo[1:], pagina))
            continue
        if not apartados:
            continue
        es_punto = bool(MARCA.match(primera))
        apartados[-1].parrafos.append((pagina, texto, es_punto))
    return apartados


COMPLETAR = {
    'Especial referencia a la lucha contra el': 'Especial referencia a la lucha contra el SIDA',
    'El control externo: el Tribunal de': 'El control externo: el Tribunal de Cuentas',
    "Turismo '": 'Turismo',
}


def completar_titulos(apartados: list[Apartado]) -> list[Apartado]:
    for a in apartados:
        if a.titulo in COMPLETAR:
            completo = COMPLETAR[a.titulo]
            resto = completo[len(a.titulo):].strip()
            a.titulo = completo
            if a.parrafos and a.parrafos[0][1].startswith(resto) and len(a.parrafos[0][1]) < len(resto) + 3:
                a.parrafos.pop(0)
    return apartados


def subtitulos_minuscula(apartados: list[Apartado]) -> list[Apartado]:
    """En un bloque sin títulos «A)», los puntos «a)» cortos y sin punto final son títulos de apartado."""
    con_mayus = {a.bloque for a in apartados if a.titulo}
    out: list[Apartado] = []
    for a in apartados:
        if a.bloque in con_mayus:
            # El título «a)» y el párrafo que lo explica son una sola propuesta.
            unidos: list[tuple[int, str, bool]] = []
            for p in a.parrafos:
                previo = unidos[-1] if unidos else None
                if previo and es_letra_corta(previo[1]) and not p[2]:
                    unidos[-1] = (previo[0], f'{previo[1]}. {p[1]}', True)
                else:
                    unidos.append(p)
            a.parrafos = unidos
            out.append(a)
            continue
        actual = Apartado(a.bloque, a.titulo, a.pagina)
        out.append(actual)
        for p in a.parrafos:
            pagina, texto, es_punto = p
            m = re.match(r'^[a-h]\) (.+)', texto)
            if m and es_letra_corta(texto):
                actual = Apartado(a.bloque, m.group(1)[:1].upper() + m.group(1)[1:], pagina)
                out.append(actual)
                continue
            actual.parrafos.append(p)
    return [a for a in out if a.parrafos or a.titulo]


# Apartados que hacen diagnóstico: sus puntos de lista enumeran problemas, no propuestas.
APARTADO_DIAGNOSTICO = re.compile(r'causas de la situación|situación en deterioro')


def es_propuesta(texto: str, es_punto: bool, titulo_apartado: str = '') -> bool:
    if texto.endswith(':') or len(texto) < 25:
        return False
    sin_marca = MARCA.sub('', re.sub(r'^– ', '— ', texto)).strip()
    if DIAGNOSTICO.match(sin_marca):
        return False
    if es_punto and not APARTADO_DIAGNOSTICO.search(titulo_apartado):
        return True
    return bool(PROPONE.search(texto))


def categoria(bloque: int, texto: str, titulo_apartado: str = '') -> str:
    base = BLOQUES[bloque - 1][2]
    if base in BLOQUE_MANDA:
        return base
    for cat, patron in REGLAS_CATEGORIA:
        if re.search(patron, texto, re.I):
            return cat
    for cat, patron in REGLAS_CATEGORIA:
        if re.search(patron, titulo_apartado, re.I):
            return cat
    return base


VACIAS = {'de', 'del', 'la', 'las', 'el', 'los', 'en', 'que', 'a', 'al', 'y', 'e', 'o', 'u', 'con', 'por', 'para',
          'su', 'sus', 'no', 'este', 'esta', 'estos', 'estas', 'un', 'una', 'unos', 'unas', 'se', 'lo', 'como', 'sin',
          'sobre', 'entre', 'hasta', 'desde', 'cuyo', 'cuya', 'cual', 'muy', 'más', 'tan', 'sea', 'ni'}


def titulo_de(texto: str, maximo: int = 100) -> str:
    """La primera frase de la propuesta; si es larga, cortada en «;», «:» o «, » o, si no, en un espacio, y
    nunca acabada en una palabra vacía («de», «que»…)."""
    frase = re.split(r'(?<=[a-záéíóúñ)»])\. ', texto, maxsplit=1)[0].rstrip('.:;,')
    if len(frase) > maximo:
        corte = None
        for sep in ('; ', ': ', ' —', ', '):
            k = frase.rfind(sep, 0, maximo)
            if k >= 40:
                corte = frase[:k]
                break
        if corte is None:
            corte = frase[:maximo].rsplit(' ', 1)[0]
        palabras = corte.split()
        while len(palabras) > 4 and palabras[-1].lower().strip(',;:(') in VACIAS:
            palabras.pop()
        frase = ' '.join(palabras).rstrip(',;:(') + '…'
    return frase[:1].upper() + frase[1:]


def limpio(texto: str) -> str:
    texto = re.sub(r'^(?:– |\d{1,2}\.º?\s*|[a-h]\)\s+)', '', texto)
    texto = re.sub(r'^\*\s*', '', texto)
    texto = re.sub(r'\s*\*$', '', texto)
    texto = re.sub(r'\.,$', '.', texto)
    return texto[:1].upper() + texto[1:]


AGRADECIMIENTO = (
    'Este programa está en Electosfera gracias a la Biblioteca del Centro de Estudios Políticos y Constitucionales '
    '(CEPC), que digitalizó el folleto de su colección (signatura PE 000109) y nos lo envió. Le agradecemos '
    'sinceramente su ayuda, que hace posible que cualquier persona pueda leer hoy este documento.'
)

# Compromisos con cifra: (texto que identifica la propuesta, valor, unidad, texto, cita literal).
CIFRAS = [
    ('200.000 viviendas de alquiler', '200.000', 'viviendas', 'Viviendas de alquiler para jóvenes en la legislatura',
     '200.000 viviendas de alquiler para jóvenes'),
    ('40.000 pesetas', '40.000', 'pesetas al mes', 'Alquiler mensual máximo de esas viviendas', 'las 40.000 pesetas'),
    ('5.000 camas', '5.000', 'camas', 'Camas hospitalarias que se crean y redistribuyen', '5.000 camas'),
    ('1.000 salarios de investigación', '1.000', 'salarios al año', 'Salarios de investigación nuevos cada año',
     '1.000 salarios de investigación'),
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('out', nargs='?', type=Path, default=DEFAULT_OUT)
    parser.add_argument('--depurar', type=Path)
    args = parser.parse_args()

    apartados = completar_titulos(subtitulos_minuscula(trocear(leer())))

    medidas, secciones, usados = [], [], {}
    for a in apartados:
        titulo_sec = a.titulo or BLOQUES[a.bloque - 1][1]
        propuestas = [(p, t) for p, t, punto in a.parrafos if es_propuesta(t, punto, titulo_sec)]
        if not propuestas:
            continue
        nb = usados.setdefault(a.bloque, len(usados) + 1)
        sid = f'{nb}.{sum(1 for s in secciones if s["bloque"] == nb) + 1}'
        intro = []
        for p, t, punto in a.parrafos:
            if es_propuesta(t, punto, titulo_sec):
                break
            intro.append(t)
        secciones.append({'id': sid, 'bloque': nb, 'titulo': titulo_sec, 'tituloFrase': titulo_sec,
                          'intro': '\n\n'.join(intro), 'pagina': a.pagina, 'subapartados': []})
        for pagina, texto in propuestas:
            cuerpo = limpio(texto)
            titulo = titulo_de(cuerpo)
            completo = f'{titulo} {cuerpo}'
            medidas.append({
                'n': len(medidas) + 1, 'bloque': nb, 'seccion': sid, 'pagina': pagina, 'subapartado': None,
                'titulo': titulo, 'tituloFrase': titulo, 'texto': cuerpo, 'oculta': False,
                'categoria': categoria(a.bloque, completo, titulo_sec),
                'colectivos': coincidencias(completo, COLECTIVOS),
                'palancas': coincidencias(completo, EXTRA_PALANCAS),
                'territorios': coincidencias(completo, TERRITORIOS),
                'cifras': [], 'plazo': None, 'deroga': None,
            })
    bloques = []
    for b, nb in usados.items():
        bloques.append({'id': nb, 'titulo': BLOQUES[b - 1][1], 'lema': '', 'cita': '', 'intro': '',
                        'pagina': min(s['pagina'] for s in secciones if s['bloque'] == nb)})

    cifras = []
    for clave, valor, unidad, texto, cita in CIFRAS:
        medida = next((m for m in medidas if clave in m['texto']), None)
        if medida is None:
            raise SystemExit(f'Ninguna propuesta dice {clave!r}')
        medida['cifras'].append(cita)
        cifras.append({'valor': valor, 'unidad': unidad, 'texto': texto, 'contexto': cita, 'medida': medida['n']})

    introduccion = next(a for a in apartados if a.bloque == 1)
    programa = {
        'notaMetodo': (
            'El folleto procede de la Biblioteca del Centro de Estudios Políticos y Constitucionales (signatura '
            'PE 000109), que lo escaneó para este sitio. La copia de lectura ({pdf}) separa los pliegos en páginas '
            'individuales y omite las páginas en blanco. La transcripción procede '
            'con el OCR de Tesseract, con correcciones automáticas y a mano de los fallos de lectura, pero sin una '
            'revisión línea a línea: puede quedar alguna errata de lectura, y se conservan las del impreso. El '
            'programa tiene tres partes (economía y bienestar, instituciones y libertades, política exterior y '
            'defensa) y está escrito en prosa con listas: aquí cada punto de una lista y cada párrafo en prosa que '
            'propone algo concreto es una propuesta, numeradas del 1 al {n} en el orden del documento, dentro de '
            '{sections} apartados. Los puntos que hacen balance del Gobierno del PSOE y los párrafos de diagnóstico '
            'no se cuentan; los que abren un apartado son su introducción. Los bloques son los capítulos del '
            'folleto, salvo «Las grandes prioridades para la legislatura», que se parte en sus ocho apartados. '
            'Los títulos de las propuestas son su primera frase, recortada si es larga. La categoría principal de '
            'cada propuesta sale de palabras clave y del capítulo, y los colectivos, las palancas y los territorios '
            'se detectan con palabras clave, por eso son una aproximación. Los números de página corresponden a '
            'la copia de lectura.'
        ),
        'id': 'cds',
        'partido': 'Centro Democrático y Social',
        'siglas': 'CDS',
        'color': '#2ea44f',
        'colorClaro': '#bfe6c9',
        'resultados': ['cds'],
        'vacio': False,
        'programa': 'Programa electoral',
        'subtitulo': 'Programa electoral del CDS para las elecciones generales de octubre de 1989',
        'elecciones': 'Elecciones generales · 29 de octubre de 1989',
        'pdf': '/programas/cds-programa-29o-1989.pdf',
        'pdfOriginal': '/programas/originales/cds-programa-29o-1989-cepc-pe-000109-original.pdf',
        'fuentePdf': 'https://www.cepc.gob.es/biblioteca',
        'fuenteNoOficial': True,
        'agradecimiento': AGRADECIMIENTO,
        'paginas': PAGINAS,
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'La fuente del análisis es la copia facilitada por la Biblioteca del Centro de Estudios Políticos y '
            'Constitucionales (signatura PE 000109). La ficha ofrece el escaneo original y una copia de lectura con texto seleccionable. '
            'La página 2 lleva la etiqueta de la biblioteca.',
            'El folleto no lleva fecha. Se imprimió para la campaña de las elecciones del 29 de octubre de 1989: '
            'habla de «la sociedad española de 1989» y del Gobierno socialista de la legislatura que acaba.',
            'El folleto termina en la página impresa 92 con la reforma del servicio militar; no tiene un texto de '
            'cierre.',
        ],
        'presentacion': {'titulo': 'Introducción: marco conceptual',
                         'texto': '\n\n'.join(t for _, t, punto in introduccion.parrafos[:2] if not punto)},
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
    print(f'CDS 1989: {len(medidas)} propuestas, {len(bloques)} bloques, {len(secciones)} apartados -> {args.out}')
    if args.depurar:
        with open(args.depurar, 'w', encoding='utf-8') as f:
            for s in secciones:
                f.write(f"=== {s['id']} p.{s['pagina']} {s['titulo']}\n")
            for m in medidas:
                f.write(f"#{m['n']} {m['seccion']} p.{m['pagina']} {m['categoria']} | {m['titulo']}\n{m['texto']}\n\n")


if __name__ == '__main__':
    main()
