"""What the programs for the Basque Parliament of 21 April 2024 share. The programs read here are in Spanish."""

TERRITORIES = {'Euskadi': r'\bEuskadi\b|\bvasc[oa]s?\b|\bPaís Vasco\b', 'Navarra': r'\bNavarra\b',
               'España': r'\bEspa[ñn]a\b|\bEstado\b', 'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b'}
NOUNS = ('Euskadi', 'España', 'Europa', 'Bizkaia', 'Gipuzkoa', 'Álava', 'Osakidetza')
KEYWORDS = [
    (r'trastornos', 'sanidad'), (r'sector primario', 'rural'), (r'regeneración urbana', 'territorio'),
    (r'gastronom', 'identidad'), (r'relaciones', 'empleo'), (r'diáspora', 'exterior'), (r'seguridad social', 'social'),
    (r'salud|sanid|sanitari|osakidetza|farmaci|oncolog|cardiovasc|diabetes|suicidio|urgencias|enfermedad', 'sanidad'),
    (r'educa|escuela|universi|formación profesional|profesorado|alumnado', 'educacion'),
    (r'vivienda', 'vivienda'), (r'investigaci|innovaci|digital|tecnolog|ciencia', 'innovacion'),
    (r'inmigra|migraci|acogida|diversidad cultural|refugi', 'inmigracion'),
    (r'agrari|agricult|rural|pesca|alimentari|forestal|primer sector|arrantza', 'rural'),
    (r'infraestruct|movilidad|transporte|mercancías|agua', 'infraestructuras'),
    (r'ecol|energ|clim|ambient|sostenib|circular|biodiversidad|animal', 'energia'),
    (r'emergencia', 'emergencias'), (r'seguridad(?! y salud)|ertzain|policí', 'seguridad'),
    (r'justicia(?! fiscal| laboral| social)|penitenciari', 'justicia'), (r'fiscal|hacienda|financiaci', 'fiscalidad'),
    (r'empleo|trabajo|laboral|empresa|industri|econom|comercio|turismo|autónom', 'empleo'),
    (r'cultur|euskera|lengua|deport|ocio|información|medios', 'identidad'),
    (r'famili|infancia|juventud|natalidad|demográfic', 'familia'),
    (r'europ|internacional|exterior|cooperación al desarrollo', 'exterior'),
    (r'autogobierno|territori|plurinacional|municip|local', 'territorio'),
    (r'memoria|democr|convivencia|paz|participación|transparencia|gobernanza', 'democracia'),
    (r'administraci|función pública', 'administracion'),
    (r'igualdad|feminis|mujer|lgt|social|cuidados|dependencia|discapacidad|inclusión|ingresos|mayores|envejec', 'social'),
]


def head(ident, partido, siglas, color, light, programa, pdf, source, date, note):
    return {
        'id': ident, 'partido': partido, 'siglas': siglas, 'comunidad': 'País Vasco', 'color': color,
        'colorClaro': light, 'programa': programa,
        'subtitulo': f'Programa de {siglas} para las elecciones al Parlamento Vasco del 21 de abril de 2024',
        'elecciones': 'Elecciones al Parlamento Vasco · 21 de abril de 2024', 'pdf': f'/programas/{pdf}',
        'fuentePdf': source, 'fechaPdf': date,
        'notaMetodo': note + ' La categoría de cada medida sale de su capítulo. Los colectivos, las palancas y los '
                             'territorios se detectan con palabras clave. El número de página es el del PDF.',
        'observaciones': [note] if note else [],
    }
