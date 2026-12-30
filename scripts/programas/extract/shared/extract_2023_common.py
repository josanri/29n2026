"""Shared helpers for extracting and classifying 2023 general election programs.

Produces JSON files conforming strictly to `programSchema` in `src/lib/program-schema.ts`
and taxonomy IDs in `src/data/taxonomia.json`.
"""
from __future__ import annotations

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
import unicodedata
from collections import Counter

from clasificacion import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias

ELECCIONES_2023 = 'Elecciones generales · 23 de julio de 2023'

# Extend clasificacion patterns for Galician and extra Spanish/Catalan variants
EXTRA_COLECTIVOS = {
    'empresas': r'\bempres\w*|\bindustri\w*|\bcomerci\w*',
    'familias': r'\bfamili\w*|\bconciliaci[oó]n|\bnatalidad|\bcrianza|\bmaternidad|\bpaternidad',
    'infancia': r'\binfancia|\bni[ñn][oa]s?|\bmenores|\balumn\w*|\badolesc\w*|\bescolar\w*|\bcrianzas|\bnens|\bnenes',
    'inmigrantes': r'\binmigra\w*|\bimmigra\w*|\bextranjer\w*|\bestranger\w*|\brefugiad\w*|\brefugiat\w*|\basilo\b|\bmigrant\w*',
    'jovenes': r'\bj[oó]ven(?:es)?\b|\bjuventud\b|\bmoz[oa]s\b|\bmocidade\b|\bjov(?:e|es|entut)\b|\bemancipaci[oó]n?',
    'rural': r'\bagricultor\w*|\bganader\w*|\bgandeir\w*|\bpesc\w*|\bagrari\w*|\brural\w*|\bdespoblaci[oó]n|\bdespoboamento|\bpagesi\w*|\bramader\w*|\bmarisqueo',
    'autonomos': r'\baut[oó]nom[oa]s?\b|\bpymes?\b|\bpemes?\b|\bpimes?\b|\bemprendedor\w*|\bemprenedor\w*',
    'agentes': r'\bGuardia Civil\b|\bpolic[ií]a\w*|\bFuerzas Armadas\b|\bFuerzas y Cuerpos\b|\bmilitares?\b|\bMossos\b|\bErtzaintza\b|\bbomber\w*|\bej[eé]rcito',
    'mayores': r'\bmayores\b|\bmaiores\b|\bpensionistas?\b|\bpensi[oó]ns?\b|\bpensiones\b|\bjubilaci[oó]n|\bxubilaci[oó]n|\bgent gran\b|\bpersones grans\b',
    'discapacidad': r'\bdiscapacidad\w*|\bdiscapacitat\w*|\bdependencia\b|\bdepend[eè]ncia\b|\bELA\b|\bdiversidad\w* funcional',
    'mujeres': r'\bmujer(?:es)?\b|\bmulleres?\b|\bdones?\b|\bviolencia (?:machista|de g[eé]nero|sexista)|\bviol[eè]ncia (?:masclista|de g[eè]nere)|\bfeminis\w*',
    'victimas': r'\bv[ií]ctimas?\b|\bv[ií]ctimes?\b',
    'pacientes': r'\bpacientes?\b|\bpacients?\b|\blistas? de espera|\bsanidad\b|\bsanidade\b|\bsalud\b|\bsalut\b|\bsa[uú]de\b',
    'funcionarios': r'\bfuncionari\w*|\bempleados? p[uú]blicos?|\bempregad[oa]s p[uú]blic[oa]s|\bdocentes?\b|\bprofesorado\b|\bprofessorat\b|\bpersonal sanitario',
}

EXTRA_PALANCAS = {
    'ley': r'\bley(?:es)?\b|\bllei\b|\blleis\b|\blei\b|\bleis\b|\breforma\w*|\bderog\w*|\bmodificaci[oó]\w*|\bnormativ\w*|\blegisla\w*|\bC[oó]digo Penal|\bCodi Penal|\bConstituci[oó]n|\bEstatut\w*|\bprohib\w*|\bregula\w*|\bdecreto',
    'impuestos': r'\bIRPF\b|\bIVA\b|\bfiscal\w*|\bimpuestos?\b|\bimpostos?\b|\btribut\w*|\bdeducci[oó]\w*|\bbonificaci[oó]\w*|\bdesgrava\w*|\bexenci[oó]\w*|\bcotizaci[oó]\w*|\bcuotas?\b|\btasas?\b|\barancel\w*|\bIBI\b|\bsucesiones\b|\bpatrimonio\b',
    'gasto': r'\bfinanci\w*|\bfinan[cç]\w*|\binversi[oó]n\w*|\binvertir\b|\binversions\b|\bfondos?\b|\bfons\b|\bayudas?\b|\baxudas?\b|\bajuts?\b|\bsubvenci[oó]\w*|\bpresupuest\w*|\borzament\w*|\bpressupost\w*|\bdotaci[oó]\w*|\bgasto\b|\bmillones\b|\bmil[il]ons\b|\brecursos\b|\bbecas?\b|\bbolsas?\b',
    'organizacion': r'\bcrear\w*|\bcreaci[oó]\w*|\bagencia\b|\bag[eè]ncia\b|\borganismo\b|\borganisme\b|\boficina\b|\bautoridad\b|\bautoritat\b|\bconsejo\b|\bconsell\b|\btraspas\w*|\btransferencia\b|\btransfer[eè]ncia\b|\bdelegaci[oó]\w*|\bsuprimir\b|\bsupresi[oó]\w*|\bunificar\b|\bcompetencias\b|\bcompet[eè]ncies\b|\bcentralizar\b|\bventanilla\b|\bobservatorio\b',
    'plan': r'\bplan(?:es)?\b|\bpla\b|\bplans\b|\bestrategia\b|\bestrat[eè]gi\w*|\bprograma\w*|\bpacto\b|\bpacte\b|\bacuerdos?\b|\bacords?\b|\bconvenio\b|\bconveni\b|\bprotocolo\w*',
}

EXTRA_TERRITORIOS = {
    'Cataluña': r'\bCatalu[ñn]a\b|\bCatalunya\b|\bPa[iï]sos Catalans\b',
    'España': r'\bEspa[ñn]a\b|\bEspanya\b|\bEstado espa[ñn]ol\b|\bEstat espanyol\b',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUni[oó] Europea\b|\bBruselas\b|\bBrussel·les\b|\bUE\b',
    'País Vasco': r'\bPa[ií]s Vasco\b|\bEuskadi\b|\bEuskal Herria\b',
    'Navarra': r'\bNavarra\b|\bNafarroa\b',
    'Galicia': r'\bGalicia\b|\bGaliza\b',
    'Andalucía': r'\bAndaluc[ií]a\b',
    'Canarias': r'\bCanarias\b|\bCan[aà]ries\b',
    'Illes Balears': r'\bBaleares\b|\bIlles Balears\b',
    'Comunidad Valenciana': r'\bComunidad Valenciana\b|\bPa[ií]s Valenci[aà]\b',
    'Ceuta': r'\bCeuta\b',
    'Melilla': r'\bMelilla\b',
    'Iberoamérica': r'\bIberoam[eé]rica\b|\bAm[eé]rica Latina\b|\bIberosfera\b',
}

# Category keyword patterns for all 21 taxonomy categories
CATEGORY_PATTERNS = {
    'vivienda': [
        r'\bvivienda\w*|\bhabitatge\w*|\balquiler\w*|\blloguer\w*|\baluguer\w*|\bhipoteca\w*|\bokupa\w*|\bocupaci[oó]n ilegal|\bdesahucio\w*|\bdesnonament\w*|\bsuelo residencial|\bvivienda protegida|\bVPO\b|\bparque p[uú]blico de vivienda|\bzonas tensionadas|\binquilino\w*|\barrendamiento\w*',
    ],
    'sanidad': [
        r'\bsanidad\b|\bsanidade\b|\bsanitari\w*|\bsalud\b|\bsalut\b|\bsa[uú]de\b|\bhospital\w*|\batenci[oó]n primaria|\blistas? de espera|\bfarmacia\w*|\bmedicamento\w*|\bm[eé]dic[oa]s?\b|\benfermer[ií]a|\bsalud mental|\bsalut mental|\bcuidados paliativos|\bELA\b|\bSistema Nacional de Salud|\bMIR\b|\bodontolog|\bbucodental|\b[oó]ptica|\bvacuna\w*|\boncolog|\bc[aá]ncer',
    ],
    'educacion': [
        r'\beducaci[oó]n\b|\beducaci[oó]\b|\beducativ\w*|\bescuela\w*|\bescola\w*|\bcolegio\w*|\binstituto\w*|\buniversidad\w*|\buniversitat\w*|\bformaci[oó]n profesional|\bFP\b|\bbecas?\b|\bprofesorado\b|\bprofessorat\b|\bdocentes?\b|\bmaestros?\b|\balumnado\b|\balumnat\b|\bEBAU\b|\bselectividad|\bLOMLOE\b|\bconcertada\b|\bcomedor escolar|\b0 a 3|\b0-3',
    ],
    'fiscalidad': [
        r'\bIRPF\b|\bIVA\b|\bimpuesto\w*|\bimpost\w*|\bfiscalidad\b|\bfiscal\w*|\btribut\w*|\bHacienda\b|\bHisenda\b|\bAgencia Tributaria|\bdeducci[oó]n\w*|\bbonificaci[oó]n\w*|\bdefraudaci[oó]n|\bfraude fiscal|\bpara[ií]sos fiscales|\bSociedades\b|\bSucesiones\b|\bDonaciones\b|\bPatrimonio\b|\bIBI\b|\bplusval[ií]a|\brebaja fiscal|\bpresi[oó]n fiscal|\brenta\b',
    ],
    'empleo': [
        r'\bempleo\w*|\bemprego\w*|\bocupaci[oó]\b|\btrabajo\b|\btrabajador\w*|\btreball\w*|\bdesempleo\b|\bparo\b|\bSMI\b|\bsalario m[ií]nimo|\bsalario\w*|\bjornada laboral|\b32 horas|\b35 horas|\b37,5 horas|\bcontrato\w*|\bcontrataci[oó]n|\baut[oó]nom[oa]s?\b|\bRETA\b|\bEstatuto de los Trabajadores|\breforma laboral|\bdespido\w*|\bsindicat\w*|\bnegociaci[oó]n colectiva|\bSEPE\b|\bERTE\b|\bmochila austr|\babsentismo|\bsegunda oportunidad',
    ],
    'social': [
        r'\bpensi[oó]n\w*|\bpensions\b|\bpensionista\w*|\bjubilaci[oó]n|\bxubilaci[oó]n|\bSeguridad Social|\bIngreso M[ií]nimo Vital|\bIMV\b|\bdependencia\b|\bdepend[eè]ncia\b|\bdiscapacidad\w*|\bdiscapacitat\w*|\bpersonas mayores|\bmaiores\b|\bgent gran|\bsoledad no deseada|\bresidencias?\b|\bpobreza\b|\bexclusi[oó]n social|\bservicios sociales|\bserveis socials|\bLGTBI|\bigualdad de oportunidades|\btercer sector|\brenta b[aá]sica|\bcohesi[oó]n social',
    ],
    'familia': [
        r'\bfamilia\w*|\bfam[ií]li\w*|\bnatalidad\b|\bnatalitat\b|\bmaternidad\b|\bpaternidad\b|\bconciliaci[oó]n\b|\bpermiso parental|\bpermiso de nacimiento|\bcrianza\b|\binfancia\b|\binf[aà]ncia\b|\bpobreza infantil|\bmenores\b|\badolescen\w*|\bguarder[ií]a\w*|\bescuelas? infantiles?|\bfamilias? numerosas?|\bmonoparental|\bmonomarental|\bcheque beb[eé]|\bjuventud\b|\bj[oó]venes\b|\bemancipaci[oó]n',
    ],
    'energia': [
        r'\benerg[ií]a\w*|\benerg[eè]tic\w*|\bel[eé]ctric\w*|\brenovable\w*|\bsolar\b|\bfotovoltaic\w*|\be[oó]lic\w*|\bnuclear\w*|\bcentrales nucleares|\bfactura de la luz|\bmercado el[eé]ctrico|\bhidr[oó]geno\b|\bdescarbonizaci[oó]n|\bcambio clim[aá]tico|\bcanvi clim[aà]tic|\bclim[aá]tic\w*|\bmedio ambiente|\bmedi ambient|\bmedioambiente|\bbiodiversidad\w*|\becolog\w*|\beconom[ií]a circular|\bresiduos?\b|\breciclaje|\bemisiones?\b|\bCO2\b|\bautoconsumo|\btransici[oó]n ecol[oó]gica',
    ],
    'rural': [
        r'\bagricultur\w*|\bagrari\w*|\bganader[ií]a\b|\bgandeir\w*|\bpesca\w*|\bpesquer\w*|\bmarisqueo|\bPAC\b|\bPol[ií]tica Agraria Com[uú]n|\bsector primario|\bsector agroalimentario|\bagroalimentari\w*|\bmundo rural|\bmedio rural|\bm[oó]n rural|\bdespoblaci[oó]n|\bdespoboamento|\bEspa[ñn]a vaciada|\breto demogr[aá]fico|\bforestal\w*|\bmontes?\b|\bcaza\b|\bcineg[eé]tic|\bregad[ií]o|\bpagesi\w*|\bramader\w*|\bcadena alimentaria|\blobo\b',
    ],
    'infraestructuras': [
        r'\binfraestructura\w*|\bferrocarril\w*|\bferroviari\w*|\btren\w*|\bAVE\b|\bCercan[ií]as\b|\bRodalies\b|\bRENFE\b|\bADIF\b|\bcorredor mediterr[aá]neo|\bcorredor atl[aá]ntico|\bcarretera\w*|\bautov[ií]a\w*|\bautopista\w*|\bpeaje\w*|\bpuerto\w*|\baeropuerto\w*|\bAENA\b|\bmovilidad\b|\btransporte p[uú]blico|\babono transporte|\bagua\b|\bh[ií]dric\w*|\btrasvase\w*|\bsequ[ií]a|\bembalse\w*|\bcuenca\w*|\bdesaladora\w*|\bconectividad\b|\bfibra [oó]ptica|\b5G\b|\btelecomunicacion\w*',
    ],
    'innovacion': [
        r'\binnovaci[oó]n\b|\bI\+D|\binvestigaci[oó]n\b|\brecerca\b|\bciencia\b|\bcient[ií]fic\w*|\btecnolog[ií]a\w*|\binteligencia artificial|\bdigitalizaci[oó]n\b|\bdigital\w*|\bindustria\w*|\breindustrializaci[oó]n|\bautomoci[oó]n|\bsemiconductor|\bpymes?\b|\bempresas?\b|\bemprendimiento\b|\bstartups?\b|\bproductividad\b|\bcompetitividad\b|\bturismo\b|\bcomercio\b|\bfondos europeos|\bNext Generation|\bPERTE\b|\beconom[ií]a\b|\bPIB\b|\binflaci[oó]n|\bbanca\b|\bconsumidor\w*',
    ],
    'justicia': [
        r'\bjusticia\b|\bjust[ií]cia\b|\bjudicial\w*|\bjueces?\b|\bmagistrad\w*|\bCGPJ\b|\bConsejo General del Poder Judicial|\bFiscal[ií]a\b|\bFiscal General|\btribunal\w*|\bjuzgado\w*|\bC[oó]digo Penal|\bCodi Penal|\bcorrupci[oó]n\b|\baforamiento\w*|\bindulto\w*|\bamnist[ií]a\b|\bmalversaci[oó]n|\bsedici[oó]n|\bprisi[oó]n permanente|\bpenitenciari\w*|\bEstado de derecho|\bseguridad jur[ií]dica|\bLey de Enjuiciamiento',
    ],
    'seguridad': [
        r'\bseguridad ciudadana|\bdelincuencia|\bcrimen organizado|\bnarcotr[aá]fico|\breincidencia|\bmultirreincidencia|\bFuerzas y Cuerpos de Seguridad|\bPolic[ií]a Nacional|\bGuardia Civil|\bpolic[ií]a\w*|\bMossos|\bErtzaintza|\bviolencia de g[eé]nero|\bviolencia machista|\bviol[eè]ncia masclista|\bviolencia sexual|\bviolencia intrafamiliar|\btrata de seres|\bciberseguridad|\bterrorismo\b|\bdisturbios\b|\bseguridad vial|\bDGT\b',
    ],
    'inmigracion': [
        r'\binmigraci[oó]n\b|\bimmigraci[oó]\b|\binmigrante\w*|\bmigraci[oó]n\b|\bmigrante\w*|\bmigratori\w*|\bfrontera\w*|\basilo\b|\brefugiad\w*|\bextranjer[ií]a|\bestrangeria|\bnacionalidad\b|\bexpulsi[oó]n\b|\bretorno\b|\bCIE\b|\bMENA\b|\bregularizaci[oó]n\b|\bvisado\w*|\bpermiso de residencia',
    ],
    'defensa': [
        r'\bdefensa\b|\bFuerzas Armadas|\bej[eé]rcito\w*|\bmilitar\w*|\bOTAN\b|\bNATO\b|\bindustria de defensa|\barmamento|\bsoldados?\b|\bmarineros?\b|\bseguridad nacional|\bgeopol[ií]tic',
    ],
    'emergencias': [
        r'\bemergencia\w*|\bprotecci[oó]n civil|\bcat[aá]strofe\w*|\bincendio\w* forestal|\binundaci[oó]n\w*|\bDANA\b|\bvolc[aá]n|\bLa Palma|\bbomberos?\b|\bUME\b|\bdesastres? naturales?',
    ],
    'democracia': [
        r'\bdemocracia\b|\bdemocr[aà]cia\b|\binstitucion\w*|\bParlamento\b|\bCongreso\b|\bSenado\b|\bCortes Generales|\belectoral\w*|\bLOREG\b|\bvoto\b|\btransparencia\b|\bTribunal Constitucional|\bCIS\b|\bRTVE\b|\bmedios de comunicaci[oó]n|\blibertad de expresi[oó]n|\blibertad de prensa|\bLey Mordaza|\bSeguridad Ciudadana|\bsecretos oficiales|\bparticipaci[oó]n ciudadana|\brefer[eé]ndum\b|\bmonarqu[ií]a|\brep[uú]blica\b|\bregimen del 78',
    ],
    'territorio': [
        r'\bauton[oó]mic\w*|\bautogobierno\b|\bautogovern\b|\bEstatuto de Autonom[ií]a|\bEstatut\b|\bcompetencia\w*|\btraspaso\w*|\btransferencia\w*|\bfinanciaci[oó]n auton[oó]mica|\bfinan[cç]ament|\bd[eé]ficit fiscal|\bconcierto econ[oó]mico|\bconvenio econ[oó]mico|\bcupo\b|\bfuero\w*|\bREF\b|\bR[eé]gimen Econ[oó]mico y Fiscal|\binsularidad|\bCeuta y Melilla|\bunidad de Espa[ñn]a|\bmercado [uú]nico|\bautodeterminaci[oó]n|\bindependencia\b|\bsoberan[ií]a\b|\bsobirania\b|\bfederal\w*|\bplurinacional|\bdescentralizaci[oó]n|\bmunicipios?\b|\bayuntamientos?\b|\badministraci[oó]n local|\bdeuda hist[oó]rica',
    ],
    'administracion': [
        r'\badministraci[oó]n p[uú]blica|\badministraciones p[uú]blicas|\bburocracia|\bsimplificaci[oó]n administrativa|\bventanilla [uú]nica|\bgasto p[uú]blico|\bd[eé]ficit p[uú]blico|\bdeuda p[uú]blica|\bauditor[ií]a|\bsubvenciones?\b|\bempleo p[uú]blico|\bfuncionari\w*|\bempleados? p[uú]blicos?|\boposiciones?\b|\bcontrataci[oó]n p[uú]blica|\bcita previa|\bministerios?\b|\bestabilidad presupuestaria|\bPresupuestos Generales',
    ],
    'identidad': [
        r'\blengua\w*|\bllengua\w*|\bling[uü][ií]stic\w*|\bcatal[aá]n\b|\bcatal[aà]\b|\bgallego\b|\bgalego\b|\beuskera\b|\beuskara\b|\bespa[ñn]ol\b|\bcastellano\b|\bcultura\w*|\bpatrimonio hist[oó]rico|\bpatrimonio cultural|\bmemoria hist[oó]rica|\bmemoria democr[aá]tica|\bv[ií]ctimas del terrorismo|\bETA\b|\bdeporte\w*|\besport\w*|\bcine\b|\baudiovisual|\btaurino|\btauromaquia|\bs[ií]mbolos?\b|\bbandera\b|\bflamenco\b|\barte\b|\bmuseo\w*|\blibro\w*|\bbiblioteca\w*',
    ],
    'exterior': [
        r'\bpol[ií]tica exterior|\bacci[oó]n exterior|\bUni[oó]n Europea|\beurope[oa]s?\b|\bBruselas\b|\binternacional\w*|\bcooperaci[oó]n al desarrollo|\bcooperaci[oó]n internacional|\b0,7%|\bIberoam[eé]rica|\bAm[eé]rica Latina|\bIberosfera|\bMagreb|\bMarruecos|\bS[aá]hara|\bGibraltar|\bUcrania|\bPalestina|\bONU\b|\bNaciones Unidas|\bcomercio exterior|\bdiplomacia|\bembajada\w*|\bconsulado\w*|\bexterior\b',
    ],
}

VALID_CATEGORIES = set(CATEGORY_PATTERNS.keys())

VERBOS_COMUNES = [
    'impulsar', 'garantizar', 'crear', 'aprobar', 'promover', 'reformar',
    'reforzar', 'establecer', 'mejorar', 'desarrollar', 'fomentar', 'eliminar',
    'reducir', 'ampliar', 'proteger', 'asegurar', 'defender', 'aumentar',
    'derogar', 'exigir', 'facilitar', 'apoyar', 'potenciar', 'reclamar',
    'suprimir', 'modernizar', 'combatir', 'recuperar', 'consolidar', 'dotar',
    'implantar', 'revisar', 'regular', 'construir', 'invertir', 'avanzar',
    'garantir', 'impulsar', 'crear', 'aprovar', 'promoure', 'reformar',
    'reforçar', 'establir', 'millorar', 'desenvolupar', 'fomentar', 'eliminar',
    'reduir', 'ampliar', 'protegir', 'assegurar', 'defensar', 'augmentar',
    'derogar', 'exigir', 'facilitar', 'reclamar', 'suprimir', 'recuperar',
]

# Normalize conjugated / Catalan / Galician verbs to canonical Spanish infinitive for `verbos` stats
VERB_STEM_MAP = [
    (r'^(?:impuls|foment)\w*', 'impulsar'),
    (r'^(?:garant)\w*', 'garantizar'),
    (r'^(?:crea|creem|crearem|crearemos)\w*', 'crear'),
    (r'^(?:aprob|aprov)\w*', 'aprobar'),
    (r'^(?:promov|promour|promocion)\w*', 'promover'),
    (r'^(?:reform|modific)\w*', 'reformar'),
    (r'^(?:reforz|refor[cç]|fortalec|enfort)\w*', 'reforzar'),
    (r'^(?:establec|establ)\w*', 'establecer'),
    (r'^(?:mejor|millor|mellor)\w*', 'mejorar'),
    (r'^(?:desarroll|desenvolv)\w*', 'desarrollar'),
    (r'^(?:elimin|suprim|acabar)\w*', 'eliminar'),
    (r'^(?:reduc|redu|rebaj|baixar)\w*', 'reducir'),
    (r'^(?:ampli|aument|augment|increment)\w*', 'ampliar'),
    (r'^(?:proteg|defend|defens)\w*', 'proteger'),
    (r'^(?:derog)\w*', 'derogar'),
    (r'^(?:exig|reclam|demand)\w*', 'exigir'),
    (r'^(?:apoy|apoi|facilit)\w*', 'apoyar'),
    (r'^(?:recuper|restaur|devolv)\w*', 'recuperar'),
    (r'^(?:regul|legisl)\w*', 'regular'),
    (r'^(?:dotar|invert|financ)\w*', 'financiar'),
    (r'^(?:asegur|assegur)\w*', 'asegurar'),
    (r'^(?:combat|luch|lluit)\w*', 'combatir'),
    (r'^(?:implant|implement|pondr|poner)\w*', 'implantar'),
]

FIGURA_RE = re.compile(
    r'\b(?:'
    r'\d{1,3}(?:\.\d{3})+(?:,\d+)?\s*(?:millones?(?:\s+de\s+euros)?|euros?|€|personas?|viviendas?|plazas?|empleos?|puestos?|hect[aá]reas?|efectivos?|km|MW|GW)?'
    r'|\d+(?:[.,]\d+)?\s*%'
    r'|\d+(?:[.,]\d+)?\s*(?:millones?(?:\s+de\s+euros)?|mil\s+millones|euros?|€|horas?|d[ií]as?|semanas?|meses?|a[ñn]os?|legislaturas?)'
    r')\b',
    re.IGNORECASE,
)

PLAZO_PATTERNS = [
    (r'\b24\s*horas?\b', '24 horas'),
    (r'\b48\s*horas?\b', '48 horas'),
    (r'\bprimeros?\s+100\s+d[ií]as\b|\b100\s+d[ií]as\b', '100 días'),
    (r'\bprimer\s+a[ñn]o\b|\ben\s+un\s+a[ñn]o\b|\b1\s+a[ñn]o\b', 'Primer año'),
    (r'\b2024\b', '2024'),
    (r'\b2025\b', '2025'),
    (r'\b2026\b', '2026'),
    (r'\b2027\b', '2027'),
    (r'\b2028\b', '2028'),
    (r'\b2030\b', '2030'),
    (r'\b2035\b', '2035'),
    (r'\b2040\b', '2040'),
    (r'\b2050\b', '2050'),
    (r'\bmitad\s+de\s+la\s+legislatura\b', 'Mitad de legislatura'),
    (r'\besta\s+legislatura\b|\bpr[oó]xima\s+legislatura\b|\buna\s+legislatura\b|\ba\s+lo\s+largo\s+de\s+la\s+legislatura\b', 'Próxima legislatura'),
    (r'\bdos\s+legislaturas\b', 'Dos legislaturas'),
]

PLAZO_ORDER = [
    '24 horas', '48 horas', '100 días', 'Primer año',
    '2024', '2025', '2026', '2027', '2028',
    'Mitad de legislatura', 'Próxima legislatura', 'Dos legislaturas',
    '2030', '2035', '2040', '2050',
]


def clean_text(text: str) -> str:
    """Normalize unicode, ligatures, soft hyphens, and whitespace."""
    if not text:
        return ''
    text = unicodedata.normalize('NFC', text)
    # Fix ligatures & weird PDF glyphs
    replacements = {
        '\ufb01': 'fi',
        '\ufb02': 'fl',
        '\ufb00': 'ff',
        '\ufb03': 'ffi',
        '\ufb04': 'ffl',
        '\xad': '',
        '\u00a0': ' ',
        '\u200b': '',
        '\uf0b7': '•',
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    # Fix spaced ligature artifacts like "deﬁ enden" -> "defienden"
    text = re.sub(r'(fi|fl) ([a-záéíóúñç])', lambda m: m.group(1) + m.group(2) if m.group(0) in ('fi enden', 'fi n', 'fi nanci', 'fi scal', 'fi rma', 'fi jar', 'fi nal', 'fi cial', 'fi cacia', 'fi ciente') else m.group(0), text)
    # Join hyphenated line breaks
    text = re.sub(r'(\w)-\s*\n\s*([a-záéíóúñçüàèìòù])', r'\1\2', text)
    # Collapse spaces within lines while preserving paragraph breaks
    paras = re.split(r'\n\s*\n', text)
    cleaned_paras = []
    for p in paras:
        p = re.sub(r'\s+', ' ', p).strip()
        if p:
            cleaned_paras.append(p)
    return '\n\n'.join(cleaned_paras)


def join_lines(lines: list[str]) -> str:
    """Join PDF text lines, healing end-of-line hyphenation (including soft hyphens)."""
    out = ''
    for raw_line in lines:
        if not raw_line:
            continue
        # Detect soft hyphen or normal hyphen at end BEFORE stripping soft hyphens
        had_soft = out.endswith('\xad')
        had_hyph = out.endswith('-') and len(out) > 1 and out[-2].isalpha()
        line = unicodedata.normalize('NFC', raw_line).strip()
        if not line:
            continue
        if had_soft:
            out = out[:-1] + line
        elif had_hyph and line[0].islower():
            out = out[:-1] + line
        else:
            if out:
                out += ' '
            out += line
    return clean_text(out)


def make_sentence_case(title: str) -> str:
    """Convert an ALL CAPS title to clean sentence case, preserving known acronyms."""
    t = re.sub(r'\s+', ' ', title).strip()
    if not t:
        return ''
    letters = [c for c in t if c.isalpha()]
    if not letters:
        return t
    upper_ratio = sum(1 for c in letters if c.isupper()) / len(letters)
    if upper_ratio < 0.7:
        return t
    # Lowercase then capitalize first letter and preserve acronyms
    acronyms = {'UE', 'IRPF', 'IVA', 'PIB', 'I+D', 'I+D+I', 'I+D+i', 'FP', 'SNS', 'SMI', 'IMV', 'CGPJ',
                'OTAN', 'ONU', 'PAC', 'AVE', 'RENFE', 'ADIF', 'LGTBI', 'LGTBI+', 'LGTBIQ+', 'PP', 'PSOE',
                'VOX', 'ERC', 'BNG', 'PNV', 'EAJ-PNV', 'UPN', 'CC', 'CUP', 'ELA', 'VPO', 'SEPE', 'ERTE',
                'EBAU', 'LOMLOE', 'PERTE', 'REF', 'CIE', 'DGT', 'RTVE', 'CIS', 'AENA', '5G', 'IA', 'CO2',
                'UNESCO', 'OCDE', 'BOE', 'CE', 'TC', 'TS', 'TSJ', 'ETA', 'MIR', 'ESO', 'EIR', 'PDI', 'PAS',
                'PYME', 'PYMES', 'RETA', 'IBI', 'IBEX', 'N-121-A', 'TAV', 'VW', 'XIV', 'XV', 'XXI', '23J'}
    words = t.split(' ')
    res = []
    for i, w in enumerate(words):
        bare = re.sub(r'^[^\w+]+|[^\w+]+$', '', w)
        if bare.upper() in acronyms:
            res.append(w)
        else:
            lw = w.lower()
            if i == 0:
                # Capitalize first alphabetic char
                for idx, ch in enumerate(lw):
                    if ch.isalpha():
                        lw = lw[:idx] + ch.upper() + lw[idx + 1:]
                        break
            res.append(lw)
    return ' '.join(res)


def make_short_title(text: str, max_len: int = 120) -> str:
    """Derive a clean concise measure title from the first sentence or clause."""
    t = re.sub(r'\s+', ' ', text).strip()
    if not t:
        return ''
    # First sentence
    m = re.match(r'^(.{15,160}?)(?:\.(?:\s|$)|:\s|$)', t)
    if m and len(m.group(1)) <= max_len:
        cand = m.group(1).strip().rstrip('.,;:')
        return cand
    if len(t) <= max_len:
        return t.rstrip('.,;:')
    cut = t[:max_len].rsplit(' ', 1)[0].rstrip('.,;:')
    return cut + '…'


def classify_category(titulo: str, texto: str, default_cat: str = 'administracion') -> str:
    """Classify a measure into one of the 21 valid taxonomy categories."""
    title_l = (titulo or '').lower()
    body_l = (texto or '').lower()
    scores = {}
    for cat, patterns in CATEGORY_PATTERNS.items():
        score = 0
        for pat in patterns:
            # Title matches count triple
            t_hits = len(re.findall(pat, title_l, re.IGNORECASE))
            b_hits = len(re.findall(pat, body_l, re.IGNORECASE))
            score += t_hits * 3 + b_hits
        if score > 0:
            scores[cat] = score
    if not scores:
        return default_cat if default_cat in VALID_CATEGORIES else 'administracion'
    # Pick highest score; tie-break with default_cat if tied
    max_score = max(scores.values())
    top = [c for c, s in scores.items() if s == max_score]
    if default_cat in top:
        return default_cat
    return top[0]


def extract_measure_fields(n: int, bloque: int, seccion: str, titulo: str, texto: str,
                           pagina: int | None = None, subapartado: int | None = None,
                           default_cat: str = 'administracion') -> dict:
    """Build a complete, schema-compliant measure dict."""
    titulo = clean_text(titulo).strip().rstrip('.')
    texto = clean_text(texto).strip()
    if not titulo:
        titulo = make_short_title(texto)
    if not texto:
        texto = titulo

    titulo_frase = make_sentence_case(titulo)
    full = f'{titulo} {texto}'

    cat = classify_category(titulo, texto, default_cat=default_cat)
    colectivos = coincidencias(full, EXTRA_COLECTIVOS)
    palancas = coincidencias(full, EXTRA_PALANCAS)
    territorios = coincidencias(full, EXTRA_TERRITORIOS)

    # Extract up to 4 numeric figures in this measure
    raw_figs = FIGURA_RE.findall(texto)
    cifras = []
    seen_f = set()
    for f in raw_figs:
        fn = re.sub(r'\s+', ' ', f).strip()
        # skip lone years like 2023 unless paired
        if fn in ('2023', '2022', '2021', '2020', '2019', '2018', '2015', '1978'):
            continue
        if fn not in seen_f and len(fn) >= 2:
            seen_f.add(fn)
            cifras.append(fn)
        if len(cifras) >= 4:
            break

    # Deadline
    plazo = None
    for pat, label in PLAZO_PATTERNS:
        if re.search(pat, full, re.IGNORECASE):
            plazo = label
            break

    # Repeals
    deroga = None
    m_der = re.search(r'\bderog\w*\s+(?:la\s+|el\s+|las\s+|los\s+)?([^.;,\n]{6,80})', full, re.IGNORECASE)
    if m_der:
        deroga = m_der.group(1).strip()

    med = {
        'n': n,
        'bloque': bloque,
        'seccion': seccion,
        'subapartado': subapartado,
        'titulo': titulo,
        'tituloFrase': titulo_frase,
        'texto': texto,
        'oculta': False,
        'categoria': cat,
        'colectivos': colectivos,
        'palancas': palancas,
        'territorios': territorios,
        'cifras': cifras,
        'plazo': plazo,
        'deroga': deroga,
    }
    if pagina is not None:
        med['pagina'] = pagina
    return med


def compute_program_aggregates(medidas: list[dict]) -> tuple[list[dict], list[dict], list[str], list[dict]]:
    """Compute top-level `cifras`, `plazos`, `ordenPlazos`, and `verbos` from measures."""
    # Verbos
    verb_counts = Counter()
    for m in medidas:
        txt = (m['titulo'] + ' ' + m['texto']).strip().lower()
        first_word = re.match(r'^[^\wáéíóúñçü]*([a-záéíóúñçü]+)', txt)
        if first_word:
            w = first_word.group(1)
            for pat, canon in VERB_STEM_MAP:
                if re.match(pat, w):
                    verb_counts[canon] += 1
                    break
    verbos = [{'verbo': v, 'n': c} for v, c in verb_counts.most_common(10)]

    # Plazos (sample up to 10 distinct representative deadlines)
    plazos = []
    seen_plazo_text = set()
    used_plazos = set()
    for m in medidas:
        p = m.get('plazo')
        if not p:
            continue
        key = (p, m['tituloFrase'][:60])
        if key in seen_plazo_text:
            continue
        # keep at most 2 per deadline label and 10 total
        if sum(1 for x in plazos if x['plazo'] == p) >= 2:
            continue
        seen_plazo_text.add(key)
        used_plazos.add(p)
        plazos.append({
            'plazo': p,
            'texto': make_short_title(m['tituloFrase'], 90),
            'medida': m['n'],
        })
        if len(plazos) >= 10:
            break
    orden_plazos = [p for p in PLAZO_ORDER if p in used_plazos]

    # Cifras (pick up to 6 diverse, meaningful key figures)
    cifras = []
    seen_vals = set()
    for m in medidas:
        for fig in m.get('cifras', []):
            # prefer percentages, euros, millones, or large numbers
            if not re.search(r'%|€|euro|millon|mil|horas|d[ií]as|semanas|a[ñn]os', fig, re.I):
                continue
            parts = fig.split(' ', 1)
            valor = parts[0]
            unidad = parts[1] if len(parts) > 1 else ('%' if '%' in valor else 'cifra')
            if valor.endswith('%'):
                unidad = '%'
            if valor in seen_vals:
                continue
            seen_vals.add(valor)
            cifras.append({
                'valor': valor if unidad == '%' else fig,
                'unidad': unidad,
                'texto': make_short_title(m['tituloFrase'], 85),
                'medida': m['n'],
            })
            break
        if len(cifras) >= 6:
            break

    return cifras, plazos, orden_plazos, verbos


def build_program_json(
    meta: dict,
    programa: str,
    subtitulo: str,
    pdf: str,
    paginas: int,
    presentacion_titulo: str,
    presentacion_texto: str,
    bloques: list[dict],
    secciones: list[dict],
    medidas: list[dict],
    fuente_pdf: str | None = None,
    fecha_pdf: str | None = None,
    observaciones: list[str] | None = None,
) -> dict:
    """Assemble the final program JSON dict conforming to programSchema."""
    cifras, plazos, orden_plazos, verbos = compute_program_aggregates(medidas)

    out = {
        'id': meta['id'],
        'partido': meta['partido'],
        'siglas': meta['siglas'],
    }
    if meta.get('comunidad'):
        out['comunidad'] = meta['comunidad']
    if meta.get('coalicion'):
        out['coalicion'] = True
    if observaciones:
        out['observaciones'] = observaciones
    out['vacio'] = False
    out['color'] = meta['color']
    out['colorClaro'] = meta['colorClaro']
    out['programa'] = programa
    out['subtitulo'] = subtitulo
    out['elecciones'] = ELECCIONES_2023
    out['pdf'] = pdf
    if fuente_pdf:
        out['fuentePdf'] = fuente_pdf
    out['paginas'] = paginas
    if fecha_pdf:
        out['fechaPdf'] = fecha_pdf
    out['unidadMedida'] = 'medida'
    out['unidadMedidas'] = 'medidas'
    out['presentacion'] = {
        'titulo': clean_text(presentacion_titulo),
        'texto': clean_text(presentacion_texto),
    }
    out['cifras'] = cifras
    out['plazos'] = plazos
    out['ordenPlazos'] = orden_plazos
    out['verbos'] = verbos
    out['bloques'] = bloques
    out['secciones'] = secciones
    out['medidas'] = medidas
    return out


def validate_program_dict(data: dict, taxonomia_path: str = 'src/data/taxonomia.json') -> list[str]:
    """Validate a program dict against taxonomia.json and programSchema rules."""
    with open(taxonomia_path, encoding='utf-8') as f:
        tax = json.load(f)
    valid_cats = {c['id'] for c in tax['categorias']}
    valid_cols = {c['id'] for c in tax['colectivos']}
    valid_pals = {p['id'] for p in tax['palancas']}

    errors = []
    for req in ('id', 'partido', 'siglas', 'color', 'colorClaro', 'programa', 'subtitulo', 'pdf', 'presentacion', 'cifras', 'plazos', 'ordenPlazos', 'verbos', 'bloques', 'secciones', 'medidas'):
        if req not in data:
            errors.append(f'Missing top-level key: {req}')

    if data.get('vacio') is True:
        return errors

    if not data.get('medidas'):
        errors.append('No medidas extracted')
    if not data.get('bloques'):
        errors.append('No bloques extracted')
    if not data.get('secciones'):
        errors.append('No secciones extracted')

    block_ids = {b['id'] for b in data.get('bloques', [])}
    sec_ids = {s['id'] for s in data.get('secciones', [])}
    seen_n = set()

    for m in data.get('medidas', []):
        n = m.get('n')
        if n in seen_n:
            errors.append(f'Duplicate measure n={n}')
        seen_n.add(n)
        if m.get('bloque') not in block_ids:
            errors.append(f'Measure {n} references unknown bloque {m.get("bloque")}')
        if m.get('seccion') not in sec_ids:
            errors.append(f'Measure {n} references unknown seccion {m.get("seccion")}')
        if m.get('categoria') not in valid_cats:
            errors.append(f'Measure {n} invalid categoria: {m.get("categoria")}')
        for col in m.get('colectivos', []):
            if col not in valid_cols:
                errors.append(f'Measure {n} invalid colectivo: {col}')
        for pal in m.get('palancas', []):
            if pal not in valid_pals:
                errors.append(f'Measure {n} invalid palanca: {pal}')
        if not m.get('titulo') or not m.get('texto'):
            errors.append(f'Measure {n} empty titulo or texto')

    return errors
