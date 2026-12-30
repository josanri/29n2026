"""Utilidades compartidas para extraer programas electorales del archivo GVA Argos (2000-2008).

Reutiliza `prog_lib` (`COLECTIVOS`, `PALANCAS`, `TERRITORIOS`, `coincidencias`, `unir`, `frase_titulo`, `limpiar`,
`titulo_y_texto`, `frase_con`) y aporta limpieza de cabeceras GVA Argos, clasificación editorial por palabras clave
para las 21 categorías de `taxonomia.json` (castellano y catalán) y construcción multi-sección/subapartado.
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

from prog_lib import (  # noqa: E402
    COLECTIVOS,
    PALANCAS,
    TERRITORIOS,
    coincidencias,
    frase_con,
    frase_titulo,
    limpiar,
    titulo_y_texto,
    unir,
)

GVA_NOISE_RE = re.compile(
    r'^(?:PRESIDÈNCIA DE LA GENERALITAT VALENCIANA|Url:\s*https?://|'
    r'UNITAT DE DOCUMENTACI|P\s*R\s*O\s*G\s*R\s*A\s*M\s*A\s*S|'
    r'e\s*l\s*e\s*c\s*t\s*o\s*r\s*a\s*l\s*e\s*s|E\s*L\s*E\s*C\s*C\s*I\s*O\s*N\s*E\s*S|'
    r'CATÀLEG EN LÍNIA|BUTLLETÍ DE|SUMARIS ELECTRÒNICS|BASE DE DADES DE INFORMACIÓ|'
    r'POLÍTICA DE ACTUALITAT|CATÀLEG DE RECURSOS|SOBRE ADMINISTRACIONS I|POLÍTIQUES PÚBLIQUES|'
    r'estem|a$|Ací podrà trobar|recursos documentals|els seus problemes|Visite les nostres|'
    r'\d{1,3})$',
    re.I,
)

CAT_COLECTIVOS = {
    'empresas': r'\bempres(?:a|es|arial|arials|ari|aris)\b|\bind[uú]stri(?:a|es|al|als)\b',
    'familias': r'\bfam[ií]li(?:a|es)\b|\bconciliaci[oó]\b|\bnatalitat\b|\bcrian[cç]a\b',
    'infancia': r'\binf[aà]ncia\b|\binfantil\w*|\bnens?\b|\bnenes\b|\bmenors\b|\balumnat\b|\badolesc\w+',
    'inmigrantes': r'\bimmigra\w*|\bestranger\w*|\brefugiat\w*|\basil\b|\bmigrant\w*|\bnouvingut\w*',
    'jovenes': r'\bjov(?:e|es|entut)\b|\bemancipaci[oó]\b',
    'rural': r'\bpagesi\w*|\bramader\w*|\bagr[aà]ri\w*|\bm[oó]n rural\b|\bdespoblament\b|\bpescador\w*',
    'autonomos': r'\baut[oò]noms?\b|\bpimes?\b|\bmicropimes?\b|\bemprenedor\w*|\bpetit[ae]s? empres\w*',
    'agentes': r'\bMossos\b|\bGu[aà]rdia Civil\b|\bpolici(?:a|es)\b|\bbombers\b|\bmilitars?\b',
    'mayores': r'\bgent gran\b|\bpersones grans\b|\bpensionist(?:a|es)\b|\bpensions\b|\bjubilaci[oó]\b',
    'discapacidad': r'\bdiscapacitat\w*|\bdepend[eè]ncia\b|\bdiversitat funcional\b',
    'mujeres': r'\bdon(?:a|es)\b|\bviol[eè]ncia (?:masclista|de g[eè]nere)\b|\bmaternitat\b|\bfeminis\w*',
    'victimas': r'\bv[ií]ctim(?:a|es)\b',
    'pacientes': r'\bpacients?\b|\bsalut\b|\bsanit[aà]ri\w*|\bllistes? d[\'’]espera\b',
    'funcionarios': r'\bfuncionari\w*|\bempleats? p[uú]blics?\b|\bprofessorat\b|\bmestres\b|\bdocents?\b',
}

CAT_PALANCAS = {
    'ley': r'\bllei\b|\blleis\b|\breform\w*|\bderog\w*|\bnormativ\w*|\blegisla\w*|\bCodi Penal\b|\bEstatut\w*|\bprohib\w*',
    'impuestos': r'\bIRPF\b|\bIVA\b|\bfiscal\w*|\bimpost(?:os)?\b|\btribut\w*|\bdeducci\w*|\bbonificaci\w*|\bexempci\w*|\bcotitzaci\w*',
    'gasto': r'\bfinan[cç]\w*|\binversi[oó]\b|\binversions\b|\bfons\b|\bajuts?\b|\bsubvenci\w*|\bpressupost\w*|\bdotaci[oó]\b|\bmilions\b',
    'organizacion': r'\bcrear\b|\bcreaci[oó]\b|\bag[eè]ncia\b|\borganisme\b|\boficina\b|\bconsell\b|\btrasp[aà]s\w*|\btransfer[eè]ncia\b|\bsuprimir\b|\bsupressi[oó]\b|\bcompet[eè]ncies\b',
    'plan': r'\bpla\b|\bplans\b|\bestrat[eè]gi\w*|\bprogram(?:a|es)\b|\bpacte\b|\bacords?\b|\bconveni\b',
}

CAT_TERRITORIOS = {
    'Cataluña': r'\bCatalunya\b|\bGeneralitat de Catalunya\b',
    'España': r'\bEspanya\b|\bEstat espanyol\b',
    'Unión Europea': r'\bUni[oó] Europea\b|\bBrussel·les\b|\bUE\b',
    'Aragón': r'\bArag[oó]\b',
    'País Vasco': r'\bEuskadi\b|\bPa[ií]s Basc\b',
    'Comunidad Valenciana': r'\bPa[ií]s Valenci[aà]\b|\bComunitat Valenciana\b',
    'Baleares': r'\bIlles Balears\b',
}

EXTRA_TERRITORIOS = {
    'Aragón': r'\bArag[oó]n\b|\baragon[eé]s\w*\b|\bZaragoza\b|\bHuesca\b|\bTeruel\b|\bPirineo\b|\bEbro\b',
    'España': r'\bEspa[ñn]a\b|\bEstado espa[ñn]ol\b',
}

# Reglas ponderadas de clasificación por categoría (valen en ES y CA).
CATEGORY_RULES = [
    ('vivienda', 3, r'\bviviend\w*|\bhabitatg\w*|\balquiler\w*|\blloguer\w*|\bhipotec\w*|\bVPO\b|\bsuelo urbanizable\b|\bsòl\b|\bdesahuci\w*|\bdesnonament\w*|\bocupaci[oó]n\b'),
    ('sanidad', 3, r'\bsanidad\b|\bsanitat\b|\bsanitari\w*|\bhospital\w*|\bm[eé]dic\w*|\bmetg\w*|\benfermer\w*|\binfermer\w*|\bfarm[aà]c\w*|\bsalud\b|\bsalut\b|\bdependencia sanitaria\b|\blistas de espera\b|\bllistes d\'espera\b|\bmental\b|\babort\w*|\bveterinari\w*'),
    ('educacion', 3, r'\beducaci[oó]n?\b|\bensenyan[cç]a\b|\benseñanza\b|\bescolar\w*|\bescola\b|\buniversidad\w*|\buniversitat\w*|\bbecas?\b|\bbeques\b|\bprofesor\w*|\bprofessor\w*|\bdocent\w*|\bFP\b|\bformaci[oó]n profesional\b|\bLOGSE\b|\bLOCE\b|\bguarder[ií]\w*|\bllar d\'infants\b'),
    ('justicia', 3, r'\bjusticia\b|\bjust[ií]cia\b|\bjudicial\w*|\bjuec\w*|\bjutg\w*|\bmagistrad\w*|\bfiscal[ií]a\b|\bC[oó]digo Penal\b|\bCodi Penal\b|\bpenitenciari\w*|\bc[aá]rcel\w*|\bpresons?\b|\btribunal\w*|\bdelito\w*|\bdelicte\w*|\bcorrupci[oó]n?\b|\bTSJA\b|\bAudiencia Nacional\b|\bamnist[ií]a\b|\bDerecho Foral\b|\bDerecho civil\b'),
    ('seguridad', 3, r'\bseguridad ciudadana\b|\bseguretat ciutadana\b|\bpolic[ií]\w*|\bGuardia Civil\b|\bGu[aà]rdia Civil\b|\bMossos\b|\bdelincuencia\b|\bdelinqüència\b|\bterroris\w*|\bviolencia de g[eé]nero\b|\bviol[eè]ncia masclista\b|\bmaltrato\b|\bSEPRONA\b|\bnarcotr[aá]fico\b|\bcrimen\b'),
    ('inmigracion', 3, r'\binmigra\w*|\bimmigra\w*|\bextranjer\w*|\bestranger\w*|\bfrontera\w*|\basilo\b|\basil\b|\brefugiad\w*|\bFrontex\b|\bnacionalidad\b|\breagrupaci[oó]n?\b|\bvisad\w*|\bCIE\b|\bpermiso de residencia\b'),
    ('defensa', 3, r'\bdefensa\b|\bFuerzas Armadas\b|\bForces Armades\b|\bej[eé]rcito\w*|\bex[eè]rcit\b|\bOTAN\b|\bmilitar\w*|\bdesarme\b|\bdesarmament\b|\bbases militares\b|\bservicio militar\b|\binsumisi[oó]n\b|\barmas\b|\botan\b'),
    ('exterior', 3, r'\bpol[ií]tica exterior\b|\bUni[oó]n? Europea\b|\bUE\b|\bONU\b|\bNaciones Unidas\b|\bNacions Unides\b|\bcooperaci[oó]n al desarrollo\b|\bcooperaci[oó] al desenvolupament\b|\b0,7\s*%|\bOMC\b|\bdeuda externa\b|\bMarruecos\b|\bIberoam[eé]rica\b|\bHispanoam[eé]rica\b|\binternacional\w*\b|\bcomercio justo\b|\bcomerç just\b'),
    ('energia', 3, r'\benerg[ií]\w*|\brenovable\w*|\bnuclear\w*|\bel[eé]ctric\w*|\bclim[aá]tic\w*|\bemisiones\b|\bemissions\b|\bKioto\b|\bcontaminaci[oó]n?\b|\bresiduo\w*|\bresidus\b|\bbasura\b|\breciclaj\w*|\breciclatge\b|\bsostenib\w*|\bmedio ambiente\b|\bmedi ambient\b|\becolog\w*|\bcarbono\b'),
    ('infraestructuras', 3, r'\binfraestructura\w*|\bferrocarril\w*|\btren\w*|\bAVE\b|\bautov[ií]a\w*|\bcarretera\w*|\baeropuert\w*|\baeroport\w*|\bpuerto\w*|\bports?\b|\bembalse\w*|\btrasvase\w*|\btransvasament\w*|\bregad[ií]o\w*|\bPlan Hidrol[oó]gico\b|\bagua\b|\baigua\b|\btelecomunicaciones\b|\bfibra [oó]ptica\b|\bbanda ancha\b|\btransporte p[uú]blico\b|\btransport p[uú]blic\b|\bmovilidad\b|\bmobilitat\b|\bbicicleta\b'),
    ('rural', 3, r'\bagricultur\w*|\bganader\w*|\bramader\w*|\bpesca\b|\bpesquer\w*|\brural\w*|\bPAC\b|\bdespoblaci[oó]n\b|\bdespoblament\b|\bmontes\b|\bforestal\w*|\bcaza\b|\bcaça\b|\bflora\b|\bfauna\b|\bbiodiversidad\b|\bparque nacional\b|\btaur\w*|\bpeleter\w*|\bcautividad\b|\bespecies protegidas\b'),
    ('fiscalidad', 3, r'\bIRPF\b|\bIVA\b|\bSociedades\b|\bPatrimonio\b|\bSucesiones\b|\bimpuesto\w*\b|\bimpost\w*\b|\bfiscal\w*\b|\btribut\w*\b|\bdeducci[oó]n?\w*\b|\bdesgravaci[oó]n?\w*\b|\bAgencia Tributaria\b|\bconcierto econ[oó]mico\b|\bcupo\b|\bfraude fiscal\b'),
    ('empleo', 3, r'\bempleo\b|\bocupaci[oó]\b|\bparo\b|\batur\b|\blaboral\w*\b|\btrabajador\w*\b|\btreballador\w*\b|\bsalario\b|\bsalari\b|\bSMI\b|\bjornada\b|\b35 horas\b|\b35 hores\b|\bsindicat\w*|\bhuelga\b|\baut[oó]nom\w*\b|\bcontrato\w*\b|\bcontract\w*\b|\btemporalidad\b|\bprecariedad\b|\bprecarietat\b|\bsiniestralidad\b'),
    ('innovacion', 3, r'\bI\+D\w*\b|\binvestigaci[oó]n?\w*\b|\brecerca\b|\binnovaci[oó]n?\w*\b|\btecnolog[ií]\w*\b|\bdigital\w*\b|\binternet\b|\bsoftware libre\b|\bprogramari lliure\b|\bPYMEs?\b|\bpimes\b|\bindustria\w*\b|\bturismo\b|\bturisme\b|\bcomercio\b|\bcomerç\b|\bcompetitividad\b|\bconsumidor\w*\b|\beconom[ií]a social\b|\bcooperativas\b'),
    ('social', 3, r'\bpensi[oó]n\w*\b|\bpensions\b|\bjubilaci[oó]n?\b|\bmayores\b|\bgent gran\b|\btercera edad\b|\bdiscapacidad\w*\b|\bdiscapacitat\w*\b|\bdependencia\b|\bdepend[eè]ncia\b|\bservicios sociales\b|\bserveis socials\b|\bpobreza\b|\bpobresa\b|\bexclusi[oó]n\b|\brenta b[aá]sica\b|\bdesigualdad\b|\bLGTB\b|\bhomosexual\w*\b|\btransexual\w*\b|\bviudedad\b'),
    ('familia', 3, r'\bfamilia\w*\b|\bfam[ií]l\w*\b|\bconciliaci[oó]n?\b|\bmaternidad\b|\bmaternitat\b|\bnatalidad\b|\bnatalitat\b|\binfancia\b|\binf[aà]ncia\b|\bjuventud\b|\bjoventut\b|\bj[oó]venes\b|\bjoves\b|\bmenores\b|\bmenors\b|\bpermiso de paternidad\b|\bama de casa\b'),
    ('identidad', 3, r'\bcultura\w*\b|\blengua\w*\b|\bllengua\w*\b|\bcatal[aá]n?\b|\baragon[eé]s\b|\bpatrimonio\b|\bmuseo\w*\b|\bmuseu\w*\b|\barchivo\w*\b|\bbiblioteca\w*\b|\bmud[eé]jar\b|\bteatro\b|\bcine\b|\bdeporte\b|\besport\b|\bmemoria hist[oó]rica\b|\bv[ií]ctimas del terrorismo\b|\btauromaquia\b|\btorero\b|\btoros\b|\bidentidad\b'),
    ('territorio', 3, r'\bEstatuto de Autonom[ií]a\b|\bEstatut\b|\bautogobierno\b|\bautogovern\b|\bfederal\w*\b|\bauton[oó]mic\w*\b|\bCCAA\b|\btransferencia\w*\b|\btraspas\w*\b|\btrasp[aà]s\b|\bfinanciaci[oó]n auton[oó]mica\b|\bfinan[cç]ament\b|\bdiputaciones\b|\bcomarcas\b|\bcomarcal\w*\b|\bLOFCA\b|\bFondo de Compensaci[oó]n\b|\bSenado\b|\bSenat\b'),
    ('administracion', 3, r'\badministraci[oó]n p[uú]blica\b|\badministraci[oó]n perif[eé]rica\b|\bfunci[oó]n p[uú]blica\b|\bfuncionari\w*\b|\bempleados p[uú]blicos\b|\bburocracia\b|\bSubdelegaciones\b|\bMinisterios?\b|\bagencia estatal\b|\bDefensor del\b|\bcenso\b|\bgasto p[uú]blico\b|\bdéficit\b|\bdeuda p[uú]blica\b|\bsubvenciones p[uú]blicas\b|\bcontratos p[uú]blicos\b'),
    ('democracia', 3, r'\bley electoral\b|\bsistema electoral\b|\blistas abiertas\b|\belectorales\b|\bparticipaci[oó]n ciudadana\b|\brefer[eé]ndum\b|\breferendos\b|\btransparencia\b|\btransfuguismo\b|\bCongreso\b|\bParlamento\b|\bmonarqu[ií]a\b|\bRep[uú]blica\b|\bConstituci[oó]n\b|\bconstituyente\b|\blaico\b|\bConcordato\b|\bmedios de comunicaci[oó]n\b|\btelevisi[oó]n p[uú]blica\b'),
    ('emergencias', 3, r'\bemergencia\w*\b|\bprotecci[oó]n civil\b|\bcat[aá]strofe\w*\b|\bincendi(?:o|os) forestal\w*\b|\binundaci[oó]n\w*\b|\bsequ[ií]a\b|\bsalvamento\b'),
]


def clasificar_medida(texto: str, default_cat: str) -> str:
    """Clasifica una medida en una de las 21 categorías de `taxonomia.json` por coincidencia ponderada."""
    scores = {}
    for cat, weight, pat in CATEGORY_RULES:
        hits = re.findall(pat, texto, re.I)
        if hits:
            scores[cat] = scores.get(cat, 0) + weight * len(hits)
    if not scores:
        return default_cat
    best_cat, best_score = max(scores.items(), key=lambda kv: kv[1])
    # Si hay empate o señal débil (solo 1 hit) frente a la categoría del apartado, respetar la del apartado si también tiene señal.
    if default_cat in scores and scores[default_cat] >= best_score - 3:
        return default_cat
    if best_score < 6 and default_cat:
        return default_cat
    return best_cat


def detectar_metadatos(texto: str, lang: str = 'es', extra_territorios=None):
    """Detecta colectivos, palancas y territorios usando `prog_lib` + extensiones catalán/regional."""
    cols = coincidencias(texto, COLECTIVOS)
    pals = coincidencias(texto, PALANCAS)
    terrs = coincidencias(texto, TERRITORIOS)
    terrs.extend(coincidencias(texto, EXTRA_TERRITORIOS))
    if lang == 'ca':
        cols.extend(coincidencias(texto, CAT_COLECTIVOS))
        pals.extend(coincidencias(texto, CAT_PALANCAS))
        terrs.extend(coincidencias(texto, CAT_TERRITORIOS))
    if extra_territorios:
        terrs = list(extra_territorios) + terrs
    return (
        list(dict.fromkeys(cols)),
        list(dict.fromkeys(pals)),
        list(dict.fromkeys(terrs)),
    )


def limpiar_gva(texto: str) -> str:
    """Limpia líneas de ruido GVA Argos y recompone guiones de corte de línea."""
    texto = texto.replace('\xad', '').replace('\xa0', ' ')
    lines = []
    for raw in texto.splitlines():
        s = raw.strip()
        if not s or GVA_NOISE_RE.match(s):
            continue
        lines.append(s)
    return unir(lines)


def acortar_titulo(completo: str, limit: int = 120):
    """Devuelve `(titulo, texto)` sacando la primera frase si es corta o acortando al límite."""
    completo = limpiar(completo)
    titulo, sigue = titulo_y_texto(completo)
    titulo = titulo.rstrip(' .:')
    if len(titulo) > limit:
        titulo = titulo[: limit - 3].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        return titulo, completo
    if not sigue:
        return titulo, completo
    return titulo, sigue


def construir_programa(
    *,
    pid: str,
    partido: str,
    siglas: str,
    color: str,
    color_claro: str,
    programa: str,
    subtitulo: str,
    elecciones: str,
    pdf: str,
    fuente_pdf: str,
    paginas: int,
    fecha_pdf: str,
    presentacion_titulo: str,
    presentacion_texto: str,
    bloques: list,
    secciones: list,
    medidas_raw: list,
    comunidad: str = '',
    coalicion: bool = False,
    resultados: list = None,
    unidad_medida: str = 'medida',
    unidad_medidas: str = 'medidas',
    observaciones: list = None,
    nota_metodo: str = '',
    cifras: list = None,
    plazos: list = None,
    orden_plazos: list = None,
    deroga: dict = None,
    lang: str = 'es',
    extra_territorios=None,
) -> dict:
    """Construye un JSON válido según `src/lib/program-schema.ts`."""
    medidas = []
    for n, m in enumerate(medidas_raw, 1):
        completo = limpiar(m['completo'])
        if 'titulo' in m and 'texto' in m:
            tit = limpiar(m['titulo']).rstrip(' .:')
            txt = limpiar(m['texto'])
        else:
            tit, txt = acortar_titulo(completo)
        cols, pals, terrs = detectar_metadatos(completo, lang=lang, extra_territorios=extra_territorios)
        cat = m.get('categoria') or clasificar_medida(completo, m.get('default_cat', 'democracia'))
        medidas.append({
            'n': n,
            'bloque': m['bloque'],
            'seccion': m['seccion'],
            'pagina': m['pagina'],
            'subapartado': m.get('subapartado'),
            'titulo': tit,
            'tituloFrase': tit,
            'texto': txt,
            'oculta': False,
            'categoria': cat,
            'colectivos': cols,
            'palancas': pals,
            'territorios': terrs,
            'cifras': [],
            'plazo': None,
            'deroga': None,
            '_completo': completo,
        })

    def buscar(prueba: str):
        halladas = [x for x in medidas if prueba in x['_completo']]
        assert len(halladas) == 1, f'[{pid}] «{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras_out = []
    for c in cifras or []:
        m = buscar(c['contexto'])
        frag = frase_con(m['_completo'], c['contexto'])
        if frag not in m['cifras']:
            m['cifras'].append(frag)
        cifras_out.append({
            'valor': c['valor'],
            'unidad': c['unidad'],
            'texto': c['texto'],
            'contexto': c['contexto'],
            'medida': m['n'],
        })

    plazos_out = []
    for p in plazos or []:
        m = buscar(p['prueba'])
        assert not m['plazo'], f"[{pid}] La medida {m['n']} ya tiene plazo"
        m['plazo'] = p['plazo']
        plazos_out.append({'plazo': p['plazo'], 'texto': p['texto'], 'medida': m['n']})

    for prueba, ley in (deroga or {}).items():
        m = buscar(prueba)
        assert 'derog' in m['_completo'].lower(), f"[{pid}] La medida {m['n']} no dice «derog»"
        m['deroga'] = ley

    for m in medidas:
        del m['_completo']

    doc = {
        'id': pid,
        'partido': partido,
        'siglas': siglas,
        **({'comunidad': comunidad} if comunidad else {}),
        **({'resultados': resultados} if resultados is not None else {}),
        'color': color,
        'colorClaro': color_claro,
        'coalicion': coalicion,
        'vacio': False,
        'programa': programa,
        'subtitulo': subtitulo,
        'elecciones': elecciones,
        'pdf': pdf,
        'fuentePdf': fuente_pdf,
        'fuenteNoOficial': True,
        'paginas': paginas,
        'fechaPdf': fecha_pdf,
        'unidadMedida': unidad_medida,
        'unidadMedidas': unidad_medidas,
        **({'notaMetodo': nota_metodo} if nota_metodo else {}),
        'observaciones': observaciones or [],
        'presentacion': {'titulo': presentacion_titulo, 'texto': limpiar(presentacion_texto)},
        'cifras': cifras_out,
        'plazos': plazos_out,
        'ordenPlazos': [p for p in (orden_plazos or []) if any(x['plazo'] == p for x in plazos_out)],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }
    return doc


def guardar_json(out_path: Path, data: dict):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(
        f"{data['elecciones']} | {data['id']}: "
        f"{len(data['bloques'])} bloques, {len(data['secciones'])} secciones, "
        f"{len(data['medidas'])} {data['unidadMedidas']}, {data['paginas']} páginas -> {out_path}"
    )
