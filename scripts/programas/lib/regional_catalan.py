"""What the programs for the Parlament de Catalunya of 12 May 2024 share."""

TERRITORIES = {'Catalunya': r'\bCatalunya\b|\bcatalan|\bCataluña\b|\bcatalán',
               'España': r'\bEspanya\b|\bEspa[ñn]a\b|\bEstat\b|\bEstado\b',
               'Unión Europea': r'\bUni[óo] Europea\b|\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b'}
NOUNS = ('Catalunya', 'Espanya', 'Europa', 'Cataluña', 'España', 'Barcelona', 'Pirineu')
# The first pattern found in the title of a chapter gives its category.
KEYWORDS = [
    (r'salut|sanit|sanidad', 'sanidad'), (r'educa|universit|escol|ensenyament|enseñanza|coneixement', 'educacion'),
    (r'habitatge|vivienda', 'vivienda'), (r'recerca|innovaci|\bci[èe]ncia|digital|tecnol', 'innovacion'),
    (r'immigra|inmigra|migraci|acollida|refugi', 'inmigracion'),
    (r'agricult|ramader|pesca|rural|alimenta|agr[àa]ri|campo', 'rural'),
    (r'aigua|agua|hídric|infraestruct|mobilitat|movilidad|transport|rodalies|tren', 'infraestructuras'),
    (r'energ|clim|ambient|ecol|biodiversit|residu|natura|animal|sostenib', 'energia'),
    (r'emerg[èe]nc|protecci[óo] civil|incendi', 'emergencias'),
    (r'seguretat|seguridad|policia|mossos', 'seguridad'), (r'just[íi]cia(?! social| global| fiscal| territorial)', 'justicia'),
    (r'fiscal|finan[çc]ament|financiaci|hisenda|impost|impuesto', 'fiscalidad'),
    (r'treball|ocupaci|empleo|laboral|empres|ind[úu]stria|economia|econom[íi]a|comer|turis|aut[òo]nom|pime', 'empleo'),
    (r'cultur|llengua|lengua|esport|deporte|mitjans|comunicaci', 'identidad'),
    (r'inf[àa]ncia|fam[íi]li|jov|natalitat', 'familia'),
    (r'europ|internacional|exterior|cooperaci[óo]|pau global|mediterr', 'exterior'),
    (r'municip|territor|ruralit|barris|metropol|local', 'territorio'),
    (r'refer[èe]ndum|autodetermin|independ|amnistia|sobiran|rep[úu]blica|estatut|constituci|autogovern', 'territorio'),
    (r'democr|mem[òo]ria|participaci|transpar|corrupci|institucion', 'democracia'),
    (r'administraci|funci[óo] p[úu]blica|serveis p[úu]blics', 'administracion'),
    (r'defensa|ex[èe]rcit', 'defensa'),
    (r'feminis|igualtat|igualdad|dona|mujer|lgtb|drets socials|social|depend[èe]ncia|gent gran|discapac|pobresa', 'social'),
]
NOTE = ('El programa está en catalán y aquí se reproduce sin traducir. La categoría de cada medida sale de su capítulo. '
        'Los colectivos, las palancas y los territorios se detectan con palabras clave pensadas para el castellano: en un '
        'texto en catalán recogen solo una parte. El número de página es el del PDF.')


def head(ident, partido, siglas, color, light, programa, pdf, source, date, note, extra_note=''):
    return {
        'id': ident, 'partido': partido, 'siglas': siglas, 'comunidad': 'Cataluña', 'color': color, 'colorClaro': light,
        'programa': programa, 'subtitulo': f'Programa de {siglas} para las elecciones al Parlament del 12 de mayo de 2024',
        'elecciones': 'Elecciones al Parlamento de Cataluña · 12 de mayo de 2024', 'pdf': f'/programas/{pdf}',
        'fuentePdf': source, 'fechaPdf': date, 'notaMetodo': (extra_note + ' ' + note).strip(),
        'observaciones': [extra_note] if extra_note else [],
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
    }
