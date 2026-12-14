"""Colours of the parties that the imports of the old elections left grey.

One table for all the elections, so that a party keeps its colour everywhere. Run it after an import:

    python scripts/programas/apply_party_colors.py [--dry-run]

The key is the program id of the party; ALIASES are the other ids of the same party (also the ids of
the results, without their «x-»). A party with no reliable source stays grey.
"""

OTHER_COLOR = '#8c8c8c'

# The colour that the site already uses for the party in another election.
OTHER_ELECTION = {
    'fe-jons': '#DA141C', 'recortes-cero': '#00843d', 'ph': '#ea5b1f', 'prepal': '#d20062', 'cpm': '#009739',
    'fia': '#C63C3E', 'pcpc': '#ED2A24', 'pcte': '#e3061a', 'puede': '#3E6C2B', 'upl': '#8b1d41',
    'pdsje': '#FF5AD4', 'ccd': '#009fe3', 'gbai': '#f97316', 'p-lib': '#1c3f95', 'eb': '#000000',
    'erc': '#ffa51f', 'cc': '#f4d03f',
}

# The colour of the box of the party in Spanish Wikipedia (read on 3 December 2026).
WIKIPEDIA = {
    'ahora-canarias': '#DF0101', 'axsi': '#46BC96', 'c-ex-c-r-ex-p-r-ex': '#056726', 'canda': '#11DD00',
    'centrados': '#dc0084', 'centro-moderado': '#559B7F', 'cha': '#ad0017', 'contigo': '#761031',
    'cnv': '#F19700', 'cxg': '#008000', 'el-pi': '#62D2B1', 'en-marea': '#0036FF',
    'extremadura-unida': '#085500', 'independientes-fia': '#FA5900', 'mdyc': '#429654', 'nca': '#85BD42',
    'pact': '#00929E', 'pcpa': '#DF0101', 'ppso': '#C71585', 'pr': '#2A9489', 'pxc': '#00008B',
    'pyln': '#E30F0F', 'pum-j': '#F6C293', 'ln': '#E20019', 'unio-cat': '#0033A9', 'verdes': '#36a119',
    'por-avila': '#f7d70e', 'equo': '#3e9b39', 'fn': '#2A52BE', 'psm-en': '#FF6600', 'pas': '#70AE01',
    'prc': '#bfcd16',  # logo before May 2025 (these are past elections); #b7db57 since then
    'lcr': '#DF0101', 'cdn': '#9D3E4D', 'cg': '#026CED', 'ort': '#FF0000', 'gil': '#009B31',
    'pte': '#FF0000', 'bnpg': '#2A52BE', 'pst': '#FF0000', 'lv': '#74b32a',
    'pnc': '#059085', 'mes': '#C026D3', 'aralar': '#B91C1C', 'prd': '#DF7401', 'pade': '#0E1B57',
    'uc': '#05C673', 'uce': '#FF0000', 'ir': '#FF0000', 'muc': '#FF0000', 'tc-pnc': '#660099',
    'posi': '#F34723', 'fdi': '#7F517C', 'pcarl': '#DC143C', 'pcc': '#E34234', 'pce-m-l': '#FF0000',
    'espana-2000': '#DF0101', 'msr': '#000000', 'front-republica': '#313535', 'fpg': '#2A52BE',
    'erpv': '#F95735', 'pirata-cat': '#660087', 'p-s-d': '#FF0002', 'por': '#B22222',
    'oce-br': '#FF0000', 'fut': '#FF0000', 'an18': '#00008B', 'f-a': '#294897',
    'pb': '#2A52BE', 'pap': '#11DD00', 'pspa': '#FF0000', 'izquierda-ezkerra': '#B7274D',
    'nabai': '#E95D0F', 'pdp': '#50A750', 'gxf': '#E6057F', 'sml': '#75AADB',
    'icu': '#E34234', 'upc-ac': '#FFD700', 'pctv-ehak': '#B91C1C', 'unai': '#B91C1C',
    'udf': '#2A52BE', 'uim-im': '#2A52BE', 'aipf': '#2A52BE',
}

# The colour of the list of all the parties of the site (`src/lib/all-parties.ts`).
SITE_LIST = {
    'pcpe': '#bf0e1d', 'pcoe': '#b91c1c', 'fe': '#1f2937', 'dn': '#1e293b', 'sain': '#0d9488',
    'pfyv': '#1d4ed8', 'izqp': '#e11d48', 'si': '#eab308', 'andecha-astur': '#0284c7',
    'ruiz-mateos': '#28365d', 'udc-idcc': '#003194', 'upv': '#f0861e', 'un': '#ec008c',
    'psg-eg': '#dc2626', 'ac-inc': '#b91c1c', 'pte-uc': '#b91c1c', 'c-upc': '#c71585',
    'bloc-verds': '#f0861e', 'lve': '#22c55e', 'lv-gv': '#16a34a', 'verde': '#15803d',
}

ALIASES = {
    'fe-jons': ['fe-de-las-jons', 'fjonsa', 'fe-de-las-j'],
    'recortes-cero': ['recortes-ce'],
    'pcpe': ['p-c-p-e'],
    'pum-j': ['mundo-mas-justo'],
    'andecha-astur': ['andecha'],
    'extremadura-unida': ['eu-ex'],
    'ln': ['hrts-ln'],
    'por-avila': ['xav'],
    'psm-en': ['psm-ene'],
    'lv': ['verdes-lv', 'lv-e', 'lv-lv'],
    'erc': ['esquerra'],
    'cc': ['cc-nc-pnc', 'cca'],
    'eb': ['escanos-en-blanco'],
    'dn': ['d-n'],
    'p-lib': ['plib'],
    'uc': ['uc-cds'],
    'tc-pnc': ['tc'],
    'posi': ['p-o-s-i'],
    'espana-2000': ['es2000', 'e-2000'],
    'pcarl': ['eka'],
    'ort': ['aet'],
    'verdes': ['ev-av', 'ev-ae', 'av-mec', 'av', 'evib'],
}


def table():
    colors = {**SITE_LIST, **WIKIPEDIA, **OTHER_ELECTION}
    for key, others in ALIASES.items():
        for other in others:
            colors[other] = colors[key]
    return colors


COLORS = table()


def color_of(party_id, default=OTHER_COLOR):
    """The colour of a party by its program id or by its id in the results."""
    return COLORS.get(party_id.removeprefix('x-'), default)
