"""Utilidades compartidas para los extractores de programas catalanes (2003-2012).

Envuelve los helpers de `prog_lib` (`COLECTIVOS`, `PALANCAS`, `TERRITORIOS`, `coincidencias`, `limpiar`,
`titulo_y_texto`, `frase_con`, `frase_titulo`) permitiendo múltiples secciones por bloque y clasificación
temática en catalán validada contra `src/data/taxonomia.json`.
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

RAIZ = Path(__file__).resolve().parents[3]
TAXONOMIA = json.loads((RAIZ / 'src/data/taxonomia.json').read_text(encoding='utf-8'))
CATEGORIAS_VALIDAS = {c['id'] for c in TAXONOMIA['categorias']}
COLECTIVOS_VALIDOS = {c['id'] for c in TAXONOMIA['colectivos']}
PALANCAS_VALIDAS = {p['id'] for p in TAXONOMIA['palancas']}

# Patrones en catalán para asignar la categoría de cada sección o bloque (orden de prioridad).
REGLAS_CATEGORIA_CAT = [
    (r'salut|sanit|malalt|metge|hospital|alimenta|farmac|sida', 'sanidad'),
    (r'educa|ensenyament|universit|escola|professor|mestre|formaci[óo] professional|alumn|infantil|batxillerat|adults', 'educacion'),
    (r'habitatge|lloguer|casa teva|\bs[òo]l\b|urbanis', 'vivienda'),
    (r'recerca|innovaci|\bci[èe]ncia|coneixement|societat de la informaci|digital|tecnol|\bTIC\b|R\+D', 'innovacion'),
    (r'immigra|nouvingu|estranger|acollida|asil|refugi', 'inmigracion'),
    (r'agricult|ramader|pesca|rural|pages|agro|boscos|\bbosc\b|muntanya|agrari', 'rural'),
    (r'aigua|hidr|infraestruct|mobilitat|transport|ferrocarril|\btren|\bports?\b|portu[àa]ri|aeroport|carreter|tr[àa]nsit|vi[àa]ri|bicicleta|log[íi]stica|telecomunic', 'infraestructuras'),
    (r'energ|clim|ambient|ecol|biodiversit|residus?|natura|sostenib|paisatge|economia verda', 'energia'),
    (r'emerg[èe]nc|protecci[óo] civil|bombers|incendi', 'emergencias'),
    (r'seguretat|policia|mossos|conviv[èe]ncia|viol[èe]ncia dom[èe]stica|delinq', 'seguridad'),
    (r'just[íi]cia(?! social| global| fiscal| territorial)|penal|dret civil|jutj', 'justicia'),
    (r'fiscal|finan[çc]ament|hisenda|impost|tribut|pressupost|caixes|banca|cr[èe]dit|consum', 'fiscalidad'),
    (r'treball|ocupaci|atur|laboral|empres|ind[úu]stria|comer[çc]|turisme|aut[òo]nom|emprened|pime|feina|economia|mercat|moda', 'empleo'),
    (r'cultur|llengua|catal[àa]|esport|mitjans|comunicaci|audiovisual|patrimoni|lleure|mem[òo]ria|la[ïi]citat|religios', 'identidad'),
    (r'fam[íi]li|inf[àa]ncia|joventut|\bjove\b|fills|horaris|natalitat|emancipaci', 'familia'),
    (r'europ|internacional|exterior|cooperaci[óo]|\bm[óo]n\b|solidaritat internacional|\bpau\b', 'exterior'),
    (r'estatut|autogovern|estat propi|independ|sobiran|transici[óo] nacional|territori|municip|vegueries|comarqu|poble|barri|ciutat|catalunya', 'territorio'),
    (r'democr|participaci|transpar|corrupci|electoral|institucion|bon govern|valors|civisme|llibertats', 'democracia'),
    (r'administraci|funci[óo] p[úu]blica|serveis p[úu]blics|servidor p[úu]blic|simplificaci', 'administracion'),
    (r'defensa|ex[èe]rcit', 'defensa'),
    (r'dones|\bdona\b|igualtat|lgtb|gais|lesbian|benestar|social|depend[èe]ncia|gent gran|discapac|pobresa|exclusi[óo]|tercer sector|pensions', 'social'),
]

ENCLITICO_CAT = re.compile(
    r"^(?:ne|hi|ho|lo|la|los|les|li|se|me|te|nos|vos|en|ens|us)(?:[.,;:?!)\s]|$)",
    re.I,
)


def unir_lineas(piezas, desguionar=True):
    """Une líneas preservando guiones en enclíticos catalanes («dotar-se», «fer-ho»)."""
    resultado = ''
    for pieza in piezas:
        pieza = pieza.strip()
        if not pieza:
            continue
        if resultado.endswith('\xad'):
            resultado = resultado[:-1] + pieza
        elif (
            desguionar
            and re.search(r'[A-Za-zÀ-ÿ]-$', resultado)
            and re.match(r'[a-záéíóúñàèòïüç]', pieza)
            and not ENCLITICO_CAT.match(pieza)
        ):
            resultado = resultado[:-1] + pieza
        elif re.search(r'[A-Za-zÀ-ÿ]-$', resultado) and ENCLITICO_CAT.match(pieza):
            resultado = resultado + pieza
        else:
            resultado = f'{resultado} {pieza}'.strip()
    resultado = resultado.replace('\xad', '').replace('ﬁ', 'fi').replace('ﬂ', 'fl')
    return limpiar(resultado)


def clasificar_titulo(titulo, defecto='democracia'):
    for patron, cat in REGLAS_CATEGORIA_CAT:
        if re.search(patron, titulo, re.I):
            return cat
    return defecto


def cortar_titulo(completo, limite=125):
    titulo, sigue = titulo_y_texto(completo)
    titulo = titulo.rstrip(' .:')
    if len(titulo) > limite:
        titulo = titulo[: limite - 3].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        return titulo, completo
    return titulo, sigue


def construir_programa(cfg, bloques_raw, secciones_raw, medidas_raw):
    """Construye el diccionario del programa completo y valida todos los IDs de taxonomía."""
    bloques = []
    for b in bloques_raw:
        bloques.append({
            'id': b['id'],
            'titulo': frase_titulo(b['titulo']),
            'lema': b.get('lema', ''),
            'cita': b.get('cita', ''),
            'intro': b.get('intro', ''),
            'pagina': b['pagina'],
        })

    secciones = []
    sec_cat = {}
    for s in secciones_raw:
        tit = frase_titulo(s['titulo'])
        subap = [{'titulo': frase_titulo(x['titulo']), 'intro': x.get('intro', '')} for x in s.get('subapartados', [])]
        secciones.append({
            'id': s['id'],
            'bloque': s['bloque'],
            'titulo': tit,
            'tituloFrase': tit,
            'intro': s.get('intro', ''),
            'pagina': s['pagina'],
            'subapartados': subap,
        })
        sec_cat[s['id']] = s.get('categoria') or clasificar_titulo(tit)

    excepciones = {n: c for c, lista in cfg.get('excepciones', {}).items() for n in lista}
    medidas = []
    for n, m in enumerate(medidas_raw, 1):
        if 'completo' in m:
            completo = m['completo']
            titulo, texto = cortar_titulo(completo)
        elif 'piezas' in m:
            completo = unir_lineas(m['piezas'], desguionar=cfg.get('desguionar', True))
            titulo, texto = cortar_titulo(completo)
        else:
            titulo = limpiar(m['titulo']).rstrip(' .:')
            texto = limpiar(m['texto'])
            completo = f'{titulo}. {texto}' if texto else titulo

        cat = excepciones.get(n) or m.get('categoria') or sec_cat[m['seccion']]
        assert cat in CATEGORIAS_VALIDAS, f'Categoría inválida: {cat}'
        cols = [c for c in coincidencias(completo, COLECTIVOS) if c in COLECTIVOS_VALIDOS]
        pals = [p for p in coincidencias(completo, PALANCAS) if p in PALANCAS_VALIDAS]
        ters = coincidencias(completo, TERRITORIOS)

        medidas.append({
            'n': n,
            'bloque': m['bloque'],
            'seccion': m['seccion'],
            'pagina': m['pagina'],
            'subapartado': m.get('subapartado'),
            'titulo': titulo,
            'tituloFrase': titulo,
            'texto': texto,
            'oculta': False,
            'categoria': cat,
            'colectivos': cols,
            'palancas': pals,
            'territorios': ters,
            'cifras': [],
            'plazo': None,
            'deroga': None,
            '_completo': completo,
        })

    usados_sec = {m['seccion'] for m in medidas}
    secciones = [s for s in secciones if s['id'] in usados_sec]
    usados_blk = {s['bloque'] for s in secciones}
    bloques = [b for b in bloques if b['id'] in usados_blk]

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras, plazos = [], []
    for cifra in cfg.get('cifras', []):
        m = buscar(cifra['contexto'])
        c = frase_con(m['_completo'], cifra['contexto'])
        if c not in m['cifras']:
            m['cifras'].append(c)
        cifras.append({**cifra, 'medida': m['n']})

    for plazo in cfg.get('plazos', []):
        m = buscar(plazo['prueba'])
        assert not m['plazo'], f"La medida {m['n']} tiene dos plazos"
        m['plazo'] = plazo['plazo']
        plazos.append({'plazo': plazo['plazo'], 'texto': plazo['texto'], 'medida': m['n']})

    for prueba, ley in cfg.get('deroga', {}).items():
        m = buscar(prueba)
        m['deroga'] = ley

    for m in medidas:
        del m['_completo']

    return {
        'id': cfg['id'],
        'partido': cfg['partido'],
        'siglas': cfg['siglas'],
        **({'comunidad': cfg['comunidad']} if cfg.get('comunidad') else {}),
        **({'resultados': cfg['resultados']} if cfg.get('resultados') else {}),
        **({'coalicion': cfg['coalicion']} if cfg.get('coalicion') else {}),
        'color': cfg['color'],
        'colorClaro': cfg['claro'],
        'vacio': False,
        'programa': cfg['programa'],
        'subtitulo': cfg['subtitulo'],
        'elecciones': cfg['elecciones'],
        'pdf': cfg['pdf'],
        'fuentePdf': cfg['fuente'],
        'paginas': cfg['paginas'],
        **({'fechaPdf': cfg['fecha']} if cfg.get('fecha') else {}),
        'unidadMedida': cfg.get('unidad', 'propuesta'),
        'unidadMedidas': cfg.get('unidades', 'propuestas'),
        'observaciones': cfg.get('observaciones', []),
        'presentacion': {
            'titulo': cfg.get('presentacion_titulo', cfg['programa']),
            'texto': cfg.get('presentacion', ''),
        },
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': [p for p in cfg.get('orden_plazos', []) if any(x['plazo'] == p for x in plazos)],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }


def ejecutar_programa(cfg, parse, argv=None):
    args = argv if argv is not None else sys.argv[1:]
    doc = fitz.open(args[0])
    assert len(doc) == cfg['paginas'], f"Esperadas {cfg['paginas']} páginas, hay {len(doc)}"
    bloques, secciones, medidas = parse(doc)
    if callable(cfg.get('presentacion')):
        cfg = {**cfg, 'presentacion': cfg['presentacion'](doc)}
    programa = construir_programa(cfg, bloques, secciones, medidas)
    out_path = Path(args[1])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(programa, f, ensure_ascii=False, indent=1)
        f.write('\n')
    if '--depurar' in args:
        dep_path = Path(args[args.index('--depurar') + 1])
        dep_path.parent.mkdir(parents=True, exist_ok=True)
        with open(dep_path, 'w', encoding='utf-8') as v:
            v.write(f"PRESENTACIÓN\n{programa['presentacion']['texto']}\n")
            for b in programa['bloques']:
                v.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for s in (s for s in programa['secciones'] if s['bloque'] == b['id']):
                    v.write(f"  === SECCIÓN {s['id']} {s['titulo']}\n")
                    for m in (m for m in programa['medidas'] if m['seccion'] == s['id']):
                        v.write(f"    #{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n    {m['texto']}\n")
    print(f"{len(programa['medidas'])} medidas, {len(programa['secciones'])} secciones, {len(programa['bloques'])} bloques")
