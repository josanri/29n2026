"""Construye el archivo de elecciones autonómicas (`public/archivo/autonomicas/`).

Fuentes incorporadas:
1. Andalucía (13 convocatorias, 1982–2026):
   - 2026: CSV oficial de datos abiertos (`scripts/data/autonomicas/andalucia-2026.csv`,
     https://resultadoseleccionesandalucia.es/).
   - 1982–2022: actas oficiales de la Junta Electoral de Andalucía (BOJA) y Parlamento de Andalucía.
2. Ceuta (8 convocatorias, 1995–2023) y Melilla (8 convocatorias, 1995–2023):
   - Datos oficiales del Ministerio del Interior (Infoelectoral) ya presentes en
     `public/archivo/municipales/*/municipios/51.json` y `52.json` (25 escaños D'Hondt, barrera del 5 %).
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ANDALUCIA_2026_CSV = ROOT / 'scripts/data/autonomicas/andalucia-2026.csv'
MUNICIPALES_DIR = ROOT / 'public/archivo/municipales'
OUT_DIR = ROOT / 'public/archivo/autonomicas'

PARTY_COLORS = {
    'PP': '#1d84ce',
    'P.P.': '#1d84ce',
    'AP': '#1d84ce',
    'AP-PDP-PL': '#1d84ce',
    'PSOE': '#e30613',
    'P.S.O.E.': '#e30613',
    'PSOE-A': '#e30613',
    'VOX': '#63be21',
    'ADELANTE ANDALUCÍA': '#00c46b',
    'PORA': '#7a2c85',
    'PODEMOS': '#7a2c85',
    'IU': '#a91e22',
    'IULV-CA': '#a91e22',
    'IU-CA': '#a91e22',
    'PCA-PCE': '#b91c1c',
    'CS': '#f48f1d',
    "C'S": '#f48f1d',
    'UCD': '#147d31',
    'CDS': '#2ea44f',
    'PA': '#16a34a',
    'PSA': '#16a34a',
    'ANDALUCISTAS': '#16a34a',
    'SALF': '#111111',
    'PACMA': '#0bec52',
    'CPM': '#16a34a',
    'C.P.M.': '#16a34a',
    'MDYC': '#0d9488',
    'CABALLAS': '#d97706',
    'CEUTA YA!': '#e11d48',
    'UDCE': '#d97706',
    'GIL': '#1e3a8a',
    'G.I.L.': '#1e3a8a',
    'PPL': '#2563eb',
    'SOMOS MELILLA': '#0ea5e9',
    'UPM': '#2563eb',
    'UPYD': '#e91e8c',
    'ESCAÑOS EN BLANCO': '#000000',
    'FE DE LAS JONS': '#da141c',
    'MUNDO+JUSTO': '#0ea5e9',
    'BNG': '#5bb5e6',
    'PSDEG-PSOE': '#e30613',
    'DO': '#eab308',
    'EAJ-PNV': '#2e8b57',
    'EH BILDU': '#00c1a2',
    'PSE-EE': '#e30613',
    'SUMAR': '#e51c55',
    'PSC': '#e30613',
    'JUNTS+': '#00a99d',
    'ERC': '#ffa51f',
    'COMUNS SUMAR': '#7a2c85',
    'CUP-DT': '#d4af00',
    'ALIANÇA.CAT': '#1e3a8a',
    'MÁS MADRID': '#0fdbb9',
    'PPCV': '#1d84ce',
    'PSPV-PSOE': '#e30613',
    'COMPROMÍS': '#f0861e',
    'UP-EUPV': '#7a2c85',
    # Regional parties. Colour of the box of the party in Spanish Wikipedia (read on 6 December 2026).
    'PRC': '#bfcd16',  # logo before May 2025 (green with the flag); #b7db57 since then
    'PAR': '#ffb812',
    'CHA': '#ad0017',
    'UPL': '#c71585',
    'HB': '#633000',
    'EA': '#bd2e15',
    'EE': '#000000',
    'EH': '#ad0039',
    'U.AL.': '#2e57a7',
    'UPCA': '#2e8b57',
    'PCE-EPK': '#df0101',
    'EB': '#e34234',
    'TC': '#660099',
    'SY': '#1d1d1b',
    'TERUEL EXISTE': '#037252',
    'ARAGÓN-TERUEL EXISTE': '#037252',
    'ARAGÓN EXISTE': '#037252',
    'PDSC': '#000000',
    'P.D.S.C.': '#000000',
    'PSPC': '#000007',
    'CM': '#488a43',
    'JM+': '#276b3b',
    'XAV': '#f7d70e',
    # The Basque and Navarrese branches of the PSOE keep the colour of the PSOE.
    'PSE': '#e30613',
    'PSN': '#e30613',
    'PSIB': '#e30613',
    'PP+CS': '#1d84ce',
    'PPN': '#1d84ce',
    'FAP': '#1d84ce',
    'PCE': '#b91c1c',
    'EUIB': '#a91e22',
    'EUPV': '#a91e22',
    'IUC': '#a91e22',
    'IUCLM': '#a91e22',
    'IUCM': '#a91e22',
    'IURM': '#a91e22',
    'IUN': '#a91e22',
    'IZQ': '#a91e22',
    'I-E': '#a91e22',
    'CONTIGO': '#a91e22',
    'UNIDAS': '#7a2c85',
    'ENTESA': '#a91e22',
    'UPN': '#00529b',
    'NA+': '#00529b',
    'GEROA': '#e95d0f',
    'GBAI': '#e95d0f',
    'NA-BAI': '#e95d0f',
    'CDN': '#1d4ed8',
    'BILDU': '#00c1a2',
    'EH_BILDU': '#00c1a2',
    'ARALAR': '#b91c1c',
    'PNV': '#2e8b57',
    'CC': '#facc15',
    'CCA': '#facc15',
    'AIC': '#facc15',
    'NC': '#65a30d',
    'NCA': '#65a30d',
    'ASG': '#dc2626',
    'AHI': '#0284c7',
    'FNC': '#16a34a',
    'PCN': '#16a34a',
    'ICAN': '#16a34a',
    'MÉS': '#c026d3',
    'MPM': '#c026d3',
    'MXME': '#c026d3',
    'PSM': '#c026d3',
    'UM': '#0284c7',
    'EL PI': '#0284c7',
    'CXI': '#0284c7',
    'SA UNIÓ': '#1d84ce',
    'FAC': '#0284c7',
    'FORO': '#0284c7',
    'PAS': '#2563eb',
    'URAS': '#2563eb',
    'UV': '#2563eb',
    'UPV': '#f0861e',
    'CG': '#16a34a',
    'AGE': '#0284c7',
    'EN MAREA': '#0284c7',
    'EG': '#b91c1c',
    'PSG-EG': '#b91c1c',
    'BNPG-PSG': '#5bb5e6',
    'PR': '#16a34a',
    'PR+': '#16a34a',
    'PRP': '#16a34a',
    'JUEX': '#16a34a',
    'CEX': '#16a34a',
    'PREX': '#16a34a',
    'EU-EV': '#a91e22',
    'COALICIÓ COMPROMÍS': '#f0861e',
    'AC-INC': '#b91c1c',
    'AIPF': '#2a52be',
    'EKA': '#dc143c',
    'EVIB': '#36a119',
    'GXF': '#e6057f',
    'ICU': '#e34234',
    'IU+LV-RM': '#a91e22',
    'IZQUIERDA-EZKERRA': '#b7274d',
    'NABAI': '#e95d0f',
    'NV': '#2e8b57',
    'PCC-PCE': '#b91c1c',
    'PCTV-EHAK': '#b91c1c',
    'PDP': '#50a750',
    'PACTE+COP': '#e30613',
    'SI': '#eab308',
    'SML': '#75aadb',
    'U.P.M.': '#2563eb',
    'UDF': '#2a52be',
    'UIM-IM': '#2a52be',
    'UNAI': '#b91c1c',
    'UNIDES PODEM': '#7a2c85',
    'UPC-AC': '#ffd700',
    'UPD': '#2e8b57',
}

# A second colour for the parties that would look like another party of the same election with one colour
# (UCD and PNV, ERC and Cs) and for the joint lists. The site paints it as a split square, and the maps as stripes.
# PP+Cs: the colours of the PP and of Cs. ERC: the colour of the site and the one of its box in Spanish Wikipedia.
# UCD: green and orange, the two halves of its logo (colours read from the logo).
SECOND_COLORS = {
    'PP+CS': '#f48f1d',
    'UCD': '#ff6711',
    'ERC': '#f95735',
}


def second_color_for(acronym: str) -> str | None:
    key = acronym.upper().strip()
    for prefix, color in SECOND_COLORS.items():
        if key == prefix or key.startswith((prefix + ' ', prefix + '-', prefix + '/')):
            return color
    return None


def attach_second_colors(node) -> None:
    """Adds `color2` to every party of the election that has a second colour."""
    if isinstance(node, dict):
        if isinstance(node.get('acronym'), str) and isinstance(node.get('color'), str):
            second = second_color_for(node['acronym'])
            if second:
                node['color2'] = second
        for value in node.values():
            attach_second_colors(value)
    elif isinstance(node, list):
        for value in node:
            attach_second_colors(value)


def color_for(acronym: str) -> str:
    key = acronym.upper().strip()
    for prefix, color in PARTY_COLORS.items():
        if key == prefix or key.startswith((prefix + ' ', prefix + '-', prefix + '/')):
            return color
    return '#525252'


def allocate_dhondt(parties: list[tuple[str, int]], total_seats: int, valid_votes: int, threshold: float = 0.05) -> dict[str, int]:
    """D'Hondt seat allocation with legal threshold on valid votes (5% for Ceuta & Melilla Assemblies)."""
    min_votes = valid_votes * threshold
    eligible = [(acronym, votes) for acronym, votes in parties if votes >= min_votes and votes > 0]
    quotients: list[tuple[float, int, str]] = []
    for acronym, votes in eligible:
        for d in range(1, total_seats + 1):
            quotients.append((votes / d, votes, acronym))
    quotients.sort(key=lambda item: (item[0], item[1]), reverse=True)
    seats: dict[str, int] = {}
    for _, _, acronym in quotients[:total_seats]:
        seats[acronym] = seats.get(acronym, 0) + 1
    return seats


ANDALUCIA_2026_SEATS = {
    'PP': 53,
    'PSOE-A': 28,
    'VOX': 15,
    'ADELANTE ANDALUCÍA': 8,
    'PORA': 5,
}


def parse_andalucia_2026() -> dict:
    parties = []
    with ANDALUCIA_2026_CSV.open(encoding='utf-8-sig', newline='') as handle:
        for row in csv.DictReader(handle):
            raw = row['Formación política']
            if ' - ' in raw:
                acronym, name = raw.split(' - ', 1)
            else:
                acronym, name = raw, raw
            acronym, name = acronym.strip(), name.strip()
            votes = int(re.sub(r'[^\d]', '', row['Votos']))
            share = float(row['% Votos'].replace(',', '.').strip())
            parties.append({
                'acronym': acronym,
                'name': name,
                'votes': votes,
                'share': share,
                'seats': ANDALUCIA_2026_SEATS.get(acronym.upper(), 0),
                'color': color_for(acronym),
            })

    party_votes = sum(p['votes'] for p in parties)
    top = parties[0]
    valid_votes = round(top['votes'] / (top['share'] / 100)) if top['share'] > 0 else party_votes
    return {
        'id': 'andalucia-2026',
        'communitySlug': 'andalucia',
        'communityName': 'Andalucía',
        'parliament': 'Parlamento de Andalucía',
        'totalSeats': 109,
        'year': 2026,
        'date': '2026-05-17',
        'name': 'Elecciones al Parlamento de Andalucía 2026',
        'shortName': 'Andalucía 2026',
        'sourceName': 'Resultados Elecciones Andalucía (datos abiertos)',
        'sourceUrl': 'https://resultadoseleccionesandalucia.es/',
        'partyVotes': party_votes,
        'valid': valid_votes,
        'parties': parties,
    }


# Official Parlamento de Andalucía historical elections (1982–2022), BOJA / Junta Electoral de Andalucía.
ANDALUCIA_HISTORICAL = [
    {
        'year': 2022, 'date': '2022-06-19', 'census': 6_641_903, 'voters': 3_728_155, 'valid': 3_686_377, 'turnout': 56.13,
        'sourceName': 'Junta Electoral de Andalucía (BOJA núm. 132, 12/07/2022)',
        'sourceUrl': 'https://www.juntadeandalucia.es/boja/2022/132/BOJA22-132-00008-11436-01_00264695.pdf',
        'parties': [
            ('PP', 'Partido Popular', 1_589_272, 43.11, 58),
            ('PSOE-A', 'Partido Socialista Obrero Español de Andalucía', 888_325, 24.10, 30),
            ('VOX', 'Vox', 496_618, 13.47, 14),
            ('PorA', 'Por Andalucía', 284_027, 7.70, 5),
            ('Adelante Andalucía', 'Adelante Andalucía', 168_960, 4.58, 2),
        ],
    },
    {
        'year': 2018, 'date': '2018-12-02', 'census': 6_542_076, 'voters': 3_699_962, 'valid': 3_618_591, 'turnout': 56.56,
        'sourceName': 'Junta Electoral de Andalucía (BOJA núm. 248, 26/12/2018)',
        'sourceUrl': 'https://www.juntadeandalucia.es/boja/2018/248/BOJA18-248-00008-20949-01_00148173.pdf',
        'parties': [
            ('PSOE-A', 'Partido Socialista Obrero Español de Andalucía', 1_010_889, 27.94, 33),
            ('PP', 'Partido Popular', 750_778, 20.75, 26),
            ('Cs', 'Ciudadanos', 661_371, 18.28, 21),
            ('Adelante Andalucía', 'Adelante Andalucía', 585_949, 16.19, 17),
            ('VOX', 'Vox', 396_607, 10.96, 12),
        ],
    },
    {
        'year': 2015, 'date': '2015-03-22', 'census': 6_462_626, 'voters': 4_042_967, 'valid': 4_001_818, 'turnout': 62.56,
        'sourceName': 'Junta Electoral de Andalucía (BOJA núm. 71, 15/04/2015)',
        'sourceUrl': 'https://www.juntadeandalucia.es/boja/2015/71/BOJA15-071-00005-6698-01_00067871.pdf',
        'parties': [
            ('PSOE-A', 'Partido Socialista Obrero Español de Andalucía', 1_411_755, 35.28, 47),
            ('PP', 'Partido Popular', 1_066_458, 26.65, 33),
            ('Podemos', 'Podemos', 592_371, 14.80, 15),
            ('Cs', 'Ciudadanos', 369_914, 9.24, 9),
            ('IULV-CA', 'Izquierda Unida Los Verdes - Convocatoria por Andalucía', 274_518, 6.86, 5),
        ],
    },
    {
        'year': 2012, 'date': '2012-03-25', 'census': 6_392_620, 'voters': 3_885_137, 'valid': 3_862_747, 'turnout': 60.78,
        'sourceName': 'Junta Electoral de Andalucía (BOJA núm. 74, 17/04/2012)',
        'sourceUrl': 'https://www.juntadeandalucia.es/boja/2012/74/d1.pdf',
        'parties': [
            ('PP', 'Partido Popular', 1_570_833, 40.67, 50),
            ('PSOE-A', 'Partido Socialista Obrero Español de Andalucía', 1_527_923, 39.56, 47),
            ('IULV-CA', 'Izquierda Unida Los Verdes - Convocatoria por Andalucía', 438_372, 11.35, 12),
        ],
    },
    {
        'year': 2008, 'date': '2008-03-09', 'census': 6_231_087, 'voters': 4_528_271, 'valid': 4_499_613, 'turnout': 72.67,
        'sourceName': 'Junta Electoral de Andalucía (BOJA núm. 63, 01/04/2008)',
        'sourceUrl': 'https://www.juntadeandalucia.es/boja/2008/63/d1.pdf',
        'parties': [
            ('PSOE-A', 'Partido Socialista Obrero Español de Andalucía', 2_178_296, 48.41, 56),
            ('PP', 'Partido Popular', 1_730_154, 38.45, 47),
            ('IULV-CA', 'Izquierda Unida Los Verdes - Convocatoria por Andalucía', 317_562, 7.06, 6),
        ],
    },
    {
        'year': 2004, 'date': '2004-03-14', 'census': 6_052_012, 'voters': 4_518_545, 'valid': 4_489_172, 'turnout': 74.66,
        'sourceName': 'Junta Electoral de Andalucía (BOJA núm. 62, 30/03/2004)',
        'sourceUrl': 'https://www.juntadeandalucia.es/boja/2004/62/d1.pdf',
        'parties': [
            ('PSOE-A', 'Partido Socialista Obrero Español de Andalucía', 2_260_545, 50.36, 61),
            ('PP', 'Partido Popular', 1_426_774, 31.78, 37),
            ('IULV-CA', 'Izquierda Unida Los Verdes - Convocatoria por Andalucía', 337_030, 7.51, 6),
            ('PA', 'Partido Andalucista', 276_674, 6.16, 5),
        ],
    },
    {
        'year': 2000, 'date': '2000-03-12', 'census': 5_918_722, 'voters': 4_066_830, 'valid': 4_039_832, 'turnout': 68.71,
        'sourceName': 'Junta Electoral de Andalucía (BOJA núm. 38, 30/03/2000)',
        'sourceUrl': 'https://www.juntadeandalucia.es/boja/2000/38/d1.pdf',
        'parties': [
            ('PSOE-A', 'Partido Socialista Obrero Español de Andalucía', 1_790_653, 44.32, 52),
            ('PP', 'Partido Popular', 1_535_987, 38.02, 46),
            ('IULV-CA', 'Izquierda Unida Los Verdes - Convocatoria por Andalucía', 327_435, 8.11, 6),
            ('PA', 'Partido Andalucista', 300_356, 7.43, 5),
        ],
    },
    {
        'year': 1996, 'date': '1996-03-03', 'census': 5_577_567, 'voters': 4_347_193, 'valid': 4_319_972, 'turnout': 77.94,
        'sourceName': 'Junta Electoral de Andalucía (BOJA núm. 38, 26/03/1996)',
        'sourceUrl': 'https://www.juntadeandalucia.es/boja/1996/38/d1.pdf',
        'parties': [
            ('PSOE-A', 'Partido Socialista Obrero Español de Andalucía', 1_903_160, 44.05, 52),
            ('PP', 'Partido Popular', 1_466_980, 33.96, 40),
            ('IULV-CA', 'Izquierda Unida Los Verdes - Convocatoria por Andalucía', 603_495, 13.97, 13),
            ('PA', 'Partido Andalucista', 287_764, 6.66, 4),
        ],
    },
    {
        'year': 1994, 'date': '1994-06-12', 'census': 5_389_552, 'voters': 3_626_082, 'valid': 3_604_191, 'turnout': 67.28,
        'sourceName': 'Junta Electoral de Andalucía (BOJA núm. 104, 09/07/1994)',
        'sourceUrl': 'https://www.juntadeandalucia.es/boja/1994/104/d1.pdf',
        'parties': [
            ('PSOE-A', 'Partido Socialista Obrero Español de Andalucía', 1_395_131, 38.71, 45),
            ('PP', 'Partido Popular', 1_238_252, 34.36, 41),
            ('IULV-CA', 'Izquierda Unida Los Verdes - Convocatoria por Andalucía', 689_815, 19.14, 20),
            ('PA', 'Coalición Andalucista - Poder Andaluz', 208_862, 5.79, 3),
        ],
    },
    {
        'year': 1990, 'date': '1990-06-23', 'census': 5_007_675, 'voters': 2_771_384, 'valid': 2_759_065, 'turnout': 55.34,
        'sourceName': 'Resultados Elecciones Andalucía (datos abiertos)',
        'parties': [
            ('PSOE-A', 'Partido Socialista Obrero Español de Andalucía', 1_368_576, 49.60, 62),
            ('PP', 'Partido Popular', 611_903, 22.18, 26),
            ('IULV-CA', 'Izquierda Unida - Convocatoria por Andalucía', 349_659, 12.67, 11),
            ('PA', 'Partido Andalucista', 296_613, 10.75, 10),
        ],
    },
    {
        'year': 1986, 'date': '1986-06-22', 'census': 4_819_132, 'voters': 3_405_690, 'valid': 3_348_999, 'turnout': 70.67,
        'sourceName': 'Junta Electoral de Andalucía (BOJA núm. 78, 09/08/1986)',
        'sourceUrl': 'https://www.juntadeandalucia.es/boja/1986/78/d1.pdf',
        'parties': [
            ('PSOE-A', 'Partido Socialista Obrero Español de Andalucía', 1_581_513, 47.22, 60),
            ('AP-PDP-PL', 'Coalición Popular (AP-PDP-PL)', 745_485, 22.26, 28),
            ('IU-CA', 'Izquierda Unida - Convocatoria por Andalucía', 598_889, 17.88, 19),
            ('PA', 'Partido Andalucista', 196_947, 5.88, 2),
        ],
    },
    {
        'year': 1982, 'date': '1982-05-23', 'census': 4_322_168, 'voters': 2_866_500, 'valid': 2_841_561, 'turnout': 66.32,
        'sourceName': 'Resultados Elecciones Andalucía (datos abiertos)',
        'parties': [
            ('PSOE-A', 'Partido Socialista Obrero Español de Andalucía', 1_492_830, 52.54, 66),
            ('AP', 'Alianza Popular', 483_896, 17.03, 17),
            ('UCD', 'Unión de Centro Democrático', 370_848, 13.05, 15),
            ('PCA-PCE', 'Partido Comunista de Andalucía - PCE', 243_724, 8.58, 8),
            ('PSA', 'Partido Socialista de Andalucía', 153_112, 5.39, 3),
        ],
    },
]


def build_andalucia_historical() -> list[dict]:
    out = []
    for item in ANDALUCIA_HISTORICAL:
        parties = [
            {
                'acronym': acr,
                'name': name,
                'votes': votes,
                'share': share,
                'seats': seats,
                'color': color_for(acr),
            }
            for acr, name, votes, share, seats in item['parties']
        ]
        party_votes = sum(p['votes'] for p in parties)
        valid_votes = item.get('valid') or round(parties[0]['votes'] / (parties[0]['share'] / 100))
        out.append({
            'id': f"andalucia-{item['year']}",
            'communitySlug': 'andalucia',
            'communityName': 'Andalucía',
            'parliament': 'Parlamento de Andalucía',
            'totalSeats': 109,
            'year': item['year'],
            'date': item['date'],
            'name': f"Elecciones al Parlamento de Andalucía {item['year']}",
            'shortName': f"Andalucía {item['year']}",
            'sourceName': item['sourceName'],
            'sourceUrl': item.get('sourceUrl', 'https://resultadoseleccionesandalucia.es/'),
            'census': item.get('census'),
            'voters': item.get('voters'),
            'turnout': item.get('turnout'),
            'partyVotes': party_votes,
            'valid': valid_votes,
            'parties': parties,
        })
    return out


def build_autonomous_cities() -> list[dict]:
    """Build Asamblea de Ceuta and Asamblea de Melilla elections (1995–2023) from Infoelectoral municipal archive."""
    cities = [
        ('51', 'ceuta', 'Ceuta', 'Asamblea de Ceuta'),
        ('52', 'melilla', 'Melilla', 'Asamblea de Melilla'),
    ]
    out = []
    for ym in sorted(p.name for p in MUNICIPALES_DIR.iterdir() if p.is_dir()):
        year = int(ym[:4])
        if year < 1995:
            # Ceuta and Melilla became Autonomous Cities by Leyes Orgánicas 1/1995 and 2/1995.
            continue
        resumen_path = MUNICIPALES_DIR / ym / 'resumen.json'
        date_str = json.loads(resumen_path.read_text(encoding='utf-8')).get('date', f'{year}-05-28')
        for code, slug, name, parliament in cities:
            muni_path = MUNICIPALES_DIR / ym / 'municipios' / f'{code}.json'
            if not muni_path.exists():
                continue
            area = json.loads(muni_path.read_text(encoding='utf-8'))['areas'][0]
            raw_parties: list[tuple[str, int]] = [(p[0], int(p[1])) for p in area['parties']]
            valid = int(area['valid'])
            census = int(area['census'])
            voters = int(area['voters'])
            turnout = round((voters / census) * 100, 2) if census > 0 else 0
            seats_map = allocate_dhondt(raw_parties, 25, valid, threshold=0.05)

            parties = []
            for acr, votes in raw_parties:
                share = round((votes / valid) * 100, 2) if valid > 0 else 0
                parties.append({
                    'acronym': acr,
                    'name': acr,
                    'votes': votes,
                    'share': share,
                    'seats': seats_map.get(acr, 0),
                    'color': color_for(acr),
                })

            out.append({
                'id': f'{slug}-{year}',
                'communitySlug': slug,
                'communityName': name,
                'parliament': parliament,
                'totalSeats': 25,
                'year': year,
                'date': date_str,
                'name': f'Elecciones a la {parliament} {year}',
                'shortName': f'{name} {year}',
                'sourceName': 'Ministerio del Interior (Infoelectoral)',
                'sourceUrl': 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/resultados-electorales/',
                'census': census,
                'voters': voters,
                'turnout': turnout,
                'partyVotes': sum(v for _, v in raw_parties),
                'valid': valid,
                'parties': parties,
            })
    return out


MADRID_DIR = ROOT / 'scripts/data/autonomicas/madrid'
MADRID_DATES = {
    1991: '1991-05-26', 1995: '1995-05-28', 1999: '1999-06-13', 2003: '2003-10-26',
    2007: '2007-05-27', 2011: '2011-05-22', 2015: '2015-05-24', 2019: '2019-05-26',
    2021: '2021-05-04', 2023: '2023-05-28',
}
MADRID_NAMES = {
    'PP': 'Partido Popular',
    'PSOE': 'Partido Socialista Obrero Español',
    'IU': 'Izquierda Unida',
    'UPyD': 'Unión Progreso y Democracia',
    'Podemos': 'Podemos',
    'CS': 'Ciudadanos',
    'Vox': 'Vox',
    'Más Madrid': 'Más Madrid',
}
MADRID_DIP_MAP = [
    ('Partido Popular (PP)', 'PP'),
    ('Partido Socialista Obrero Español (PSOE)', 'PSOE'),
    ('Izquierda Unida (IU)', 'IU'),
    ('Unión Progreso y Democrácia (UPyD)', 'UPyD'),
    ('Unión Progreso y Democracia (UPyD)', 'UPyD'),
    ('Podemos', 'Podemos'),
    ('Ciudadanos (CS)', 'CS'),
    ('Vox', 'Vox'),
    ('Más Madrid', 'Más Madrid'),
]


def _make_election_title(parliament: str, year: int, suffix: str = '') -> str:
    extra = f' ({suffix})' if suffix else ''
    if parliament.startswith('Parlament'):
        return f'Elecciones al {parliament} {year}{extra}'
    if parliament.startswith(('Corts', 'Cortes')):
        return f'Elecciones a las {parliament} {year}{extra}'
    return f'Elecciones a la {parliament} {year}{extra}'


def _build_oficial_entry(
    slug: str,
    community_name: str,
    parliament: str,
    item: dict,
    year_label: str | None = None,
    title_suffix: str = '',
    repetition: bool = False,
) -> dict:
    valid = item['valid']
    census = item.get('census')
    voters = item.get('voters')
    turnout = round(voters / census * 100, 2) if census and voters else None
    parties = []
    for p in item['parties']:
        acr = p['acronym']
        col = '#16a34a' if (slug == 'extremadura' and acr == 'EU') else color_for(acr)
        parties.append({
            'acronym': acr,
            'name': p['name'],
            'votes': p['votes'],
            'share': round(p['votes'] / valid * 100, 2) if valid > 0 else 0,
            'seats': p['seats'],
            'color': col,
        })
    parties.sort(key=lambda p: (-p['seats'], -p['votes']))
    eid = f"{slug}-{item['year']}-repeticion" if repetition else f"{slug}-{item['year']}"
    entry = {
        'id': eid,
        'communitySlug': slug,
        'communityName': community_name,
        'parliament': parliament,
        'totalSeats': item.get('totalSeats') or sum(p['seats'] for p in parties),
        'year': item['year'],
        'date': item['date'],
        'name': _make_election_title(parliament, item['year'], title_suffix),
        'shortName': f"{community_name} {item['year']}" + (f' ({title_suffix})' if title_suffix else ''),
        'sourceName': item['sourceName'],
        'sourceUrl': item['sourceUrl'],
        'census': census,
        'voters': voters,
        'turnout': turnout,
        'partyVotes': sum(p['votes'] for p in parties),
        'valid': valid,
        'parties': parties,
    }
    if repetition:
        entry['repetition'] = True
    if year_label:
        entry['yearLabel'] = year_label
    return entry


def build_madrid() -> list[dict]:
    """Asamblea de Madrid 1983-2023: 1991-2023 desde datos.comunidad.madrid (CC BY 4.0; 2023 con censo del BOCM),
    y 1983, 1987 y mayo de 2003 desde las proclamaciones de la Junta Electoral Provincial en el BOCM."""
    if not MADRID_DIR.exists():
        return []
    out = []
    # 1983, 1987, May 2003 from oficial.json
    oficial_path = MADRID_DIR / 'oficial.json'
    if oficial_path.exists():
        oficial = json.loads(oficial_path.read_text(encoding='utf-8'))
        for key, item in oficial.items():
            if key == '2003-05':
                out.append(_build_oficial_entry(
                    'madrid', 'Comunidad de Madrid', 'Asamblea de Madrid', item,
                    year_label='2003 (may.)', title_suffix='mayo',
                ))
            else:
                out.append(_build_oficial_entry('madrid', 'Comunidad de Madrid', 'Asamblea de Madrid', item))

    # 1991-2023 (including October 2003) from datos.comunidad.madrid
    def read_semi(path: Path) -> list[dict]:
        raw = path.read_bytes()
        text = raw.decode('utf-8-sig') if raw.startswith(b'\xef\xbb\xbf') else raw.decode('utf-8', errors='replace')
        return list(csv.DictReader(text.splitlines(), delimiter=';'))

    muni: dict[int, dict[str, int]] = {}
    for r in read_semi(MADRID_DIR / 'municipios.csv'):
        if r['Tipo territorio'] != 'Comunidad de Madrid':
            continue
        val = r['Valor'].strip().replace('.', '')
        if val.isdigit():
            muni.setdefault(int(r['Año']), {})[r['Medida']] = int(val)

    votos_by: dict[int, list[tuple[str, int]]] = {}
    for r in read_semi(MADRID_DIR / 'votos.csv'):
        if r['Tipo territorio'] != 'Comunidad de Madrid':
            continue
        if r['Candidatura'] == 'Resto de partidos':
            continue
        val = r['Valor'].strip().replace('.', '')
        if val.isdigit() and int(val) > 0:
            votos_by.setdefault(int(r['Año']), []).append((r['Candidatura'].strip(), int(val)))

    seats_by: dict[int, dict[str, int]] = {}
    total_seats_by: dict[int, int] = {}
    for r in read_semi(MADRID_DIR / 'diputados.csv'):
        c = r['Concepto'].strip()
        val = r['Valor'].strip().replace('.', '')
        if not val.isdigit() or c.startswith(('Mujeres', 'Hombres')):
            continue
        y = int(r['Año'])
        if c.startswith('Diputados a elegir'):
            total_seats_by[y] = int(val)
            continue
        for needle, acr in MADRID_DIP_MAP:
            if needle in c:
                seats_by.setdefault(y, {})[acr] = int(val)
                break

    for year, date in MADRID_DATES.items():
        m = muni.get(year, {})
        census = m.get('Electores', 0)
        voters = m.get('Votantes', 0)
        valid = m.get('Votos válidos', 0)
        source_name = 'Comunidad de Madrid · Portal de datos abiertos (Instituto de Estadística)'
        source_url = 'https://datos.comunidad.madrid/catalogo/dataset/elecciones_asamblea'
        if year == 2023:
            census = 5_211_710
            source_name = 'Junta Electoral Provincial de Madrid (BOCM núm. 136, 09/06/2023)'
            source_url = 'https://www.bocm.es/bocm-20230609-72'
        parties = []
        for acr, votes in votos_by.get(year, []):
            s = seats_by.get(year, {}).get(acr, 0)
            if s == 0 and votes < valid * 0.01:
                continue
            disp_acr = 'Cs' if acr == 'CS' else acr
            name = MADRID_NAMES.get(acr, acr)
            if year == 2023 and acr == 'Podemos':
                name = 'Podemos - IU - Alianza Verde'
            elif year == 2023 and acr == 'Más Madrid':
                name = 'Más Madrid - Verdes Equo'
            parties.append({
                'acronym': disp_acr,
                'name': name,
                'votes': votes,
                'share': round(votes / valid * 100, 2) if valid > 0 else 0,
                'seats': s,
                'color': color_for(disp_acr),
            })
        parties.sort(key=lambda p: (-p['seats'], -p['votes']))
        suffix = 'octubre' if year == 2003 else ''
        is_rep = year == 2003
        entry = {
            'id': f'madrid-{year}-repeticion' if is_rep else f'madrid-{year}',
            'communitySlug': 'madrid',
            'communityName': 'Comunidad de Madrid',
            'parliament': 'Asamblea de Madrid',
            'totalSeats': total_seats_by.get(year) or sum(p['seats'] for p in parties),
            'year': year,
            'date': date,
            'name': _make_election_title('Asamblea de Madrid', year, suffix),
            'shortName': f'Comunidad de Madrid {year}' + (f' ({suffix})' if suffix else ''),
            'sourceName': source_name,
            'sourceUrl': source_url,
            'census': census,
            'voters': voters,
            'turnout': round(voters / census * 100, 2) if census > 0 else 0,
            'partyVotes': sum(p['votes'] for p in parties),
            'valid': valid,
            'parties': parties,
        }
        if is_rep:
            entry['repetition'] = True
            entry['yearLabel'] = '2003 (rep.)'
        out.append(entry)
    return out


VALENCIA_DIR = ROOT / 'scripts/data/autonomicas/comunitat-valenciana'
VALENCIA_DATES = {
    1987: '1987-06-10', 1991: '1991-05-26', 1995: '1995-05-28', 1999: '1999-06-13',
    2003: '2003-05-25', 2007: '2007-05-27', 2011: '2011-05-22', 2015: '2015-05-24',
    2019: '2019-04-28', 2023: '2023-05-28',
}


def build_comunitat_valenciana() -> list[dict]:
    """Corts Valencianes 1983-2023: 1987-2023 desde Dades Obertes de la Generalitat Valenciana (CC BY 4.0)
    y 1983 desde la proclamación oficial en el DOGV."""
    if not VALENCIA_DIR.exists():
        return []
    out = []
    oficial_path = VALENCIA_DIR / 'oficial.json'
    if oficial_path.exists():
        for item in json.loads(oficial_path.read_text(encoding='utf-8')).values():
            out.append(_build_oficial_entry('comunitat-valenciana', 'Comunitat Valenciana', 'Corts Valencianes', item))
    gva_path = VALENCIA_DIR / 'gva-datos-abiertos.json'
    if gva_path.exists():
        gva = json.loads(gva_path.read_text(encoding='utf-8'))
        for y_str, item in gva.items():
            year = int(y_str)
            valid = item['valid']
            census = item['census']
            voters = item['voters']
            source_name = 'Generalitat Valenciana · Dades Obertes (Resultados de elecciones a Les Corts)'
            source_url = f'https://dadesobertes.gva.es/dataset/pre-result-elec-autonom-{year}'
            if year == 2023:
                source_name = 'Junta Electoral de la Comunitat Valenciana (DOGV núm. 9618, 15/06/2023)'
                source_url = 'https://dogv.gva.es/datos/2023/06/15/pdf/2023_6826.pdf'
            parties = [
                {
                    'acronym': p['acronym'],
                    'name': p['name'],
                    'votes': p['votes'],
                    'share': round(p['votes'] / valid * 100, 2) if valid > 0 else 0,
                    'seats': p['seats'],
                    'color': color_for(p['acronym']),
                }
                for p in item['parties']
            ]
            parties.sort(key=lambda p: (-p['seats'], -p['votes']))
            out.append({
                'id': f'comunitat-valenciana-{year}',
                'communitySlug': 'comunitat-valenciana',
                'communityName': 'Comunitat Valenciana',
                'parliament': 'Corts Valencianes',
                'totalSeats': item['totalSeats'],
                'year': year,
                'date': VALENCIA_DATES[year],
                'name': _make_election_title('Corts Valencianes', year),
                'shortName': f'Comunitat Valenciana {year}',
                'sourceName': source_name,
                'sourceUrl': source_url,
                'census': census,
                'voters': voters,
                'turnout': round(voters / census * 100, 2) if census > 0 else 0,
                'partyVotes': sum(p['votes'] for p in parties),
                'valid': valid,
                'parties': parties,
            })
    return out


NAVARRA_DIR = ROOT / 'scripts/data/autonomicas/navarra'
NAVARRA_DATES = {
    1983: '1983-05-08', 1987: '1987-06-10', 1991: '1991-05-26', 1995: '1995-05-28',
    1999: '1999-06-13', 2003: '2003-05-25', 2007: '2007-05-27', 2011: '2011-05-22',
    2015: '2015-05-24', 2019: '2019-05-26', 2023: '2023-05-28',
}
NAVARRA_NON_PARTY = {
    'CODCIR', 'CODMUN', 'C MUNICIPIO', 'CODIGO', 'MUNICIPIO', 'CENSO', 'CERTIF_ALTA', 'CERTIF. ALTA',
    'CENSO_TOTAL', 'CENSO TOTAL', 'VOTOS_TOTALES', 'VOTOS TOTALES', 'VOTOS_NULOS', 'VOTOS NULOS',
    'VOTOS_BLANCOS', 'VOTOS BLANCOS', 'ABSTENCIÓN', 'ABSTENCION', 'ABSTENCIONES',
    'VOTOS_VALIDOS', 'VOTOS VÁLIDOS', 'VOTOS_VÁLIDOS', 'VÁLIDOS', 'VALIDOS',
    'VOTOS_CANDIDATURAS', 'VOTOS CANDIDATURAS', 'PARTICIPACIÓN', 'BLANCO', 'BLANCOS',
    'NULOS', 'VOTOS', 'A_CANDID', 'CANDIDATURAS', '',
}
NAVARRA_ACRONYMS = {
    'EH_BILDU': 'EH Bildu',
    'GEROA_BAI': 'Geroa Bai',
    'GBAI': 'Geroa Bai',
    'CONTIGO_ZUREKIN': 'Contigo-Zurekin',
    'EA_EAJ-PNV': 'EA / EAJ-PNV',
    'IUN_NEB': 'IUN-NEB',
    'NA-BAI2011': 'NaBai 2011',
    'NA-BAI': 'NaBai',
    'I-E (n)': 'Izquierda-Ezkerra',
    'I-E': 'Izquierda-Ezkerra',
    'IZQ-EZK': 'Izquierda-Ezkerra',
    'PPN': 'PP',
    'PSN': 'PSN-PSOE',
    'PODEMOS': 'Podemos',
    'VOX': 'Vox',
    'BILDU': 'Bildu',
}
NAVARRA_NAMES = {
    'UPN': 'Unión del Pueblo Navarro',
    'PSN-PSOE': 'Partido Socialista de Navarra - PSOE',
    'PSOE': 'Partido Socialista Obrero Español',
    'EH Bildu': 'Euskal Herria Bildu',
    'Bildu': 'Bildu',
    'Geroa Bai': 'Geroa Bai',
    'PP': 'Partido Popular de Navarra',
    'Contigo-Zurekin': 'Contigo Navarra - Zurekin Nafarroa',
    'Vox': 'Vox',
    'NA+': 'Navarra Suma',
    'Podemos': 'Podemos',
    'Izquierda-Ezkerra': 'Izquierda-Ezkerra',
    'NaBai': 'Nafarroa Bai',
    'NaBai 2011': 'Nafarroa Bai 2011',
    'CDN': 'Convergencia de Demócratas de Navarra',
    'IUN-NEB': 'Izquierda Unida de Navarra - Nafarroako Ezker Batua',
    'IU-EB': 'Izquierda Unida - Ezker Batua',
    'IU': 'Izquierda Unida',
    'HB': 'Herri Batasuna',
    'EH': 'Euskal Herritarrok',
    'EA': 'Eusko Alkartasuna',
    'EA / EAJ-PNV': 'Eusko Alkartasuna / EAJ-PNV',
    'PNV': 'EAJ-PNV',
    'ARALAR': 'Aralar',
    'AP-PDP-UL': 'Coalición Popular (AP-PDP-UL)',
    'FAP': 'Federación de Partidos de Alianza Popular',
    'CDS': 'Centro Democrático y Social',
    'UDF': 'Unión Demócrata Foral',
    'EE': 'Euskadiko Ezkerra',
    'AUZOLAN': 'Auzolan',
}


def build_navarra() -> list[dict]:
    """Parlamento de Navarra 1979-2023: 1979 (Parlamento Foral, 70 escaños) desde oficial.json y 1983-2023 desde
    Open Data Navarra (CC BY 4.0, 50 escaños D'Hondt, barrera del 5 % en 1983 y del 3 % desde 1987)."""
    if not NAVARRA_DIR.exists():
        return []
    out = []
    oficial_path = NAVARRA_DIR / 'oficial.json'
    if oficial_path.exists():
        for item in json.loads(oficial_path.read_text(encoding='utf-8')).values():
            out.append(_build_oficial_entry('navarra', 'Comunidad Foral de Navarra', 'Parlamento de Navarra', item))
    for year, date in NAVARRA_DATES.items():
        path = NAVARRA_DIR / f'{year}.csv'
        if not path.exists():
            continue
        raw = path.read_bytes()
        try:
            text = raw.decode('utf-8-sig')
        except UnicodeDecodeError:
            text = raw.decode('cp1252', errors='replace')
        lines = [l for l in text.splitlines() if l.strip()]
        delim = ';' if lines[0].count(';') > lines[0].count(',') else ','
        rows = list(csv.reader(lines, delimiter=delim))
        head = [c.strip() for c in rows[0]]
        uhead = [c.upper() for c in head]

        def find_col(*names: str) -> int:
            return next(uhead.index(n) for n in names if n in uhead)

        i_cen = find_col('CENSO_TOTAL', 'CENSO TOTAL', 'CENSO')
        i_vot = find_col('VOTOS_TOTALES', 'VOTOS TOTALES', 'PARTICIPACIÓN', 'VOTOS')
        i_val = find_col('VOTOS_VALIDOS', 'VOTOS VÁLIDOS', 'VOTOS_VÁLIDOS', 'VÁLIDOS', 'VALIDOS')
        party_cols = [(i, head[i]) for i, u in enumerate(uhead) if u not in NAVARRA_NON_PARTY]

        def pint(s: str) -> int:
            s = (s or '').strip().replace('.', '').replace(',', '')
            return int(s) if s.isdigit() else 0

        census = voters = valid = 0
        pv: dict[str, int] = {a: 0 for _, a in party_cols}
        for r in rows[1:]:
            if len(r) < 5:
                continue
            if (r[1] if len(r) > 1 else '').strip().upper().startswith('TOTAL') or (r[0] or '').strip().upper().startswith('TOTAL'):
                continue
            census += pint(r[i_cen])
            voters += pint(r[i_vot])
            valid += pint(r[i_val])
            for i, a in party_cols:
                if i < len(r):
                    pv[a] += pint(r[i])

        threshold = 0.05 if year == 1983 else 0.03
        seats_map = allocate_dhondt(list(pv.items()), 50, valid, threshold=threshold)
        parties = []
        for raw_acr, votes in pv.items():
            s = seats_map.get(raw_acr, 0)
            if s == 0 and votes < valid * 0.01:
                continue
            acr = NAVARRA_ACRONYMS.get(raw_acr, raw_acr)
            parties.append({
                'acronym': acr,
                'name': NAVARRA_NAMES.get(acr, acr),
                'votes': votes,
                'share': round(votes / valid * 100, 2) if valid > 0 else 0,
                'seats': s,
                'color': color_for(acr),
            })
        parties.sort(key=lambda p: (-p['seats'], -p['votes']))
        out.append({
            'id': f'navarra-{year}',
            'communitySlug': 'navarra',
            'communityName': 'Comunidad Foral de Navarra',
            'parliament': 'Parlamento de Navarra',
            'totalSeats': 50,
            'year': year,
            'date': date,
            'name': _make_election_title('Parlamento de Navarra', year),
            'shortName': f'Navarra {year}',
            'sourceName': 'Gobierno de Navarra · Open Data Navarra (Elecciones al Parlamento de Navarra)',
            'sourceUrl': 'https://datosabiertos.navarra.es/dataset/resultados-de-las-elecciones-al-parlamento-de-navarra-agrupados-por-municipios',
            'census': census,
            'voters': voters,
            'turnout': round(voters / census * 100, 2) if census > 0 else 0,
            'partyVotes': sum(p['votes'] for p in parties),
            'valid': valid,
            'parties': parties,
        })
    return out


OFICIAL_COMMUNITIES = [
    ('galicia', 'Galicia', 'Parlamento de Galicia'),
    ('extremadura', 'Extremadura', 'Asamblea de Extremadura'),
    ('asturias', 'Principado de Asturias', 'Junta General del Principado de Asturias'),
    ('baleares', 'Illes Balears', 'Parlament de les Illes Balears'),
    ('canarias', 'Canarias', 'Parlamento de Canarias'),
    ('castilla-la-mancha', 'Castilla-La Mancha', 'Cortes de Castilla-La Mancha'),
    ('murcia', 'Región de Murcia', 'Asamblea Regional de Murcia'),
    ('la-rioja', 'La Rioja', 'Parlamento de La Rioja'),
]


def build_from_oficial() -> list[dict]:
    out = []
    for slug, community_name, parliament in OFICIAL_COMMUNITIES:
        path = ROOT / 'scripts/data/autonomicas' / slug / 'oficial.json'
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding='utf-8'))
        for item in data.values():
            out.append(_build_oficial_entry(slug, community_name, parliament, item))
    return out

ARAGON_DIR = ROOT / 'scripts/data/autonomicas/aragon'
# Siglas de las candidaturas del dataset oficial de Aragón (nombre en mayúsculas -> siglas).
ARAGON_ACRONYMS = {
    'PARTIDO SOCIALISTA OBRERO ESPAÑOL': 'PSOE',
    'PARTIDO POPULAR': 'PP',
    'PARTIDO ARAGONES REGIONALISTA': 'PAR',
    'PARTIDO ARAGONES': 'PAR',
    'PODEMOS': 'Podemos',
    'PODEMOS-EQUO': 'Podemos-Equo',
    'ALIANZA POPULAR /  PARTIDO DEMOCRATA POPULAR / UNION LIBERAL': 'AP-PDP-UL',
    'FEDERACION DE PARTIDOS DE ALIANZA POPULAR': 'AP',
    'VOX': 'Vox',
    'CHUNTA ARAGONESISTA': 'CHA',
    'CENTRO DEMOCRATICO Y SOCIAL': 'CDS',
    'COALICION IZQUIERDA UNIDA': 'IU',
    'IZQUIERDA UNIDA DE ARAGON': 'IU',
    'IZQUIERDA UNIDA- MOVIMIENTO SUMAR': 'IU-Sumar',
    'CONVERGENCIA ALTERNATIVA DE ARAGON - IZQUIERDA UNIDA': 'CHA-IU',
    'ARAGÓN EXISTE - COALICIÓN EXISTE': 'Aragón-Teruel Existe',
    'TERUEL EXISTE-COALICIÓN EXISTE': 'Aragón-Teruel Existe',
    'PODEMOS ALIANZA VERDE': 'Podemos-AV',
    'PODEMOS - ALIANZA VERDE': 'Podemos-AV',
    'PARTICO COMUNISTA DE ESPAÑA': 'PCE',
    'SE ACABÓ LA FIESTA': 'SALF',
    'UNION PROGRESO Y DEMOCRACIA': 'UPyD',
}


def _aragon_acronym(name: str) -> str:
    if name.startswith('CIUDADANOS-PARTIDO DE LA CIUDADAN'):
        return 'Cs'
    return ARAGON_ACRONYMS.get(name, name.title()[:24])


def _fix_mojibake(text: str) -> str:
    try:
        return text.encode('cp1252').decode('utf-8')
    except (UnicodeEncodeError, UnicodeDecodeError):
        return text


def build_aragon() -> list[dict]:
    """Cortes de Aragón 1983-2026 desde los datos abiertos oficiales del Gobierno de Aragón
    (https://opendata.aragon.es/, conjunto «Resultados electorales agrupados a escala autonómica (histórico)»)."""
    if not ARAGON_DIR.exists():
        return []
    dates = {r['cod_elec']: r['fecha'][:10] for r in csv.DictReader(open(ARAGON_DIR / 'procesos.csv', encoding='utf-8'))}
    totals = {r['cod_elec']: r for r in csv.DictReader(open(ARAGON_DIR / 'resultados.csv', encoding='utf-8'))}
    # El conjunto da el 2015 como 22 de mayo; el BOA núm. 108 dice «celebradas el día 24 de mayo».
    dates['CA2015'] = '2015-05-24'
    by_el: dict[str, list[dict]] = {}
    for r in csv.DictReader(open(ARAGON_DIR / 'partidos.csv', encoding='utf-8')):
        by_el.setdefault(r['cod_elec'], []).append(r)
    # Resumen de resultados de la Junta Electoral de Aragón en el BOA: fuente de cada año y, donde los datos
    # abiertos no coinciden con el boletín (1991-2003), las cifras del boletín.
    official_all = json.loads((ARAGON_DIR / 'oficial.json').read_text(encoding='utf-8'))
    out = []
    for cod, t in totals.items():
        year = int(cod[2:])
        valid = int(t['validos_c'])
        census = int(t['electores_c'])
        voters = int(t['votantes_c'])
        rows = [(_fix_mojibake(r['nombre_par']), int(r['votos_c']), int(r['electos_c'])) for r in by_el.get(cod, [])]
        source_name = 'Gobierno de Aragón · Open Data Aragón (resultados electorales, histórico)'
        source_url = 'https://opendata.aragon.es/ckan/dataset/resultados-electorales-agrupados-a-escala-autonomica-historico'
        official = official_all.get(str(year))
        if official:
            source_name, source_url = official['sourceName'], official['sourceUrl']
            if 'parties' in official:
                valid, census, voters = official['valid'], official['census'], official['voters']
                rows = [(p['name'], p['votes'], p['seats']) for p in official['parties']]
        parties = []
        for name, votes, seats in rows:
            if seats == 0 and votes < valid * 0.01:
                continue
            parties.append({
                'acronym': _aragon_acronym(name), 'name': name.title() if name.isupper() else name,
                'votes': votes, 'share': round(votes / valid * 100, 2), 'seats': seats,
                'color': color_for(_aragon_acronym(name)),
            })
        parties.sort(key=lambda p: (-p['seats'], -p['votes']))
        out.append({
            'id': f'aragon-{year}', 'communitySlug': 'aragon', 'communityName': 'Aragón',
            'parliament': 'Cortes de Aragón', 'totalSeats': sum(p['seats'] for p in parties) or 67,
            'year': year, 'date': dates[cod],
            'name': f'Elecciones a las Cortes de Aragón {year}', 'shortName': f'Aragón {year}',
            'sourceName': source_name,
            'sourceUrl': source_url,
            'census': census, 'voters': voters, 'turnout': round(voters / census * 100, 2),
            'partyVotes': sum(p['votes'] for p in parties), 'valid': valid, 'parties': parties,
        })
    return out

PV_DIR = ROOT / 'scripts/data/autonomicas/pais-vasco'
PV_DATES = {
    '80': '1980-03-09', '84': '1984-02-26', '86': '1986-11-30', '90': '1990-10-28',
    '94': '1994-10-23', '98': '1998-10-25', '01': '2001-05-13', '05': '2005-04-17',
    '09': '2009-03-01', '12': '2012-10-21', '16': '2016-09-25', '20': '2020-07-12', 'V24': '2024-04-21',
}
PV_NAMES = {
    'EAJ-PNV': 'Euzko Alderdi Jeltzalea - Partido Nacionalista Vasco',
    'EAJ-PNV / EA': 'EAJ-PNV / Eusko Alkartasuna (coalición)',
    'PSE-PSOE': 'Partido Socialista de Euskadi - PSOE',
    'PSE-EE/PSOE': 'Partido Socialista de Euskadi-Euskadiko Ezkerra (PSE-EE/PSOE)',
    'PP': 'Partido Popular', 'HB': 'Herri Batasuna', 'EE': 'Euskadiko Ezkerra', 'EA': 'Eusko Alkartasuna',
    'UCD': 'Unión de Centro Democrático', 'AP': 'Alianza Popular', 'UA': 'Unidad Alavesa', 'U.AL.': 'Unidad Alavesa',
    'EB': 'Ezker Batua - Izquierda Unida', 'EB-B': 'Ezker Batua-Berdeak', 'EB-AZ': 'Ezker Batua-Berdeak / Aliantza Berdea',
    'EH': 'Euskal Herritarrok', 'EHB': 'Euskal Herritarrok', 'EH BILDU': 'Euskal Herria Bildu', 'SUMAR': 'Sumar',
    'VOX': 'Vox', 'PCE-EPK': 'Partido Comunista de Euskadi', 'EKA': 'Eusko Abertzale Ekintza', 'CDS': 'Centro Democrático y Social',
    'AEB': 'Aralar-Ezker Batua', 'ARALAR': 'Aralar', 'D3E': 'Democracia 3 Millones', 'PODEMOS': 'Podemos',
    'PODEMOS/AHAL DUGU-IU': 'Podemos/Ahal Dugu-Izquierda Unida', 'C\'S': 'Ciudadanos',
}


def _pv_rows(path: Path) -> list[list[str]]:
    text = path.read_bytes().decode('cp1252')
    delim = ';' if text.count(';') > text.count(',') / 3 else ','
    return list(csv.reader(text.splitlines(), delimiter=delim))


def _pv_int(x: str) -> int:
    x = x.strip().replace('.', '')
    return int(x) if x.isdigit() else 0


def build_pais_vasco() -> list[dict]:
    """Parlamento Vasco 1980-2024 desde los ficheros Open Data oficiales del Gobierno Vasco
    (https://hauteskundeak.euskadi.eus/). Los escaños se cuentan en el fichero de electos de cada convocatoria."""
    if not PV_DIR.exists():
        return []
    official_all = json.loads((PV_DIR / 'oficial.json').read_text(encoding='utf-8'))
    out = []
    for code, date in PV_DATES.items():
        year = int(date[:4])
        votes_by: dict[str, int] = {}
        seats_by: dict[str, int] = {}
        census = voters = valid = 0
        if code == 'V24':
            rows = _pv_rows(PV_DIR / 'CirPV24_c.csv')
            groups, head = rows[0], rows[1]
            data = [r for r in rows[2:] if r and r[0].strip() and _pv_int(r[1]) > 0]
            census = sum(_pv_int(r[1]) for r in data)
            voters = sum(_pv_int(r[2]) for r in data)
            valid = sum(_pv_int(r[4]) for r in data)
            for ci in range(8, len(groups), 4):
                name = groups[ci].strip()
                if not name:
                    continue
                votes_by[name] = sum(_pv_int(r[ci]) for r in data if len(r) > ci)
                seats_by[name] = sum(_pv_int(r[ci + 3]) for r in data if len(r) > ci + 3)
        else:
            rows = _pv_rows(PV_DIR / f'CirP{code}_c.csv')
            hi = next(i for i, r in enumerate(rows) if r and 'mbito' in r[0].lower() or (r and r[0].strip().upper() == 'AMBITO'))
            head = [c.strip() for c in rows[hi]]
            data = [r for r in rows[hi + 1:] if r and r[0].strip() and _pv_int(r[head.index('Censo')]) > 0]
            census = sum(_pv_int(r[head.index('Censo')]) for r in data)
            voters = sum(_pv_int(r[head.index('Votantes')]) for r in data)
            valid = sum(_pv_int(r[[i for i, c in enumerate(head) if c.startswith('V') and 'lidos' in c][0]]) for r in data)
            first = next(i for i, c in enumerate(head) if c.startswith('Abstenci')) + 1
            for ci in range(first, len(head)):
                if head[ci]:
                    votes_by[head[ci]] = sum(_pv_int(r[ci]) for r in data if len(r) > ci)
            erows = _pv_rows(PV_DIR / f'ElecP{code}_c.csv')
            si = next(i for i, r in enumerate(erows) if any(c.strip().lower() == 'partido' for c in r))
            pc = [c.strip().lower() for c in erows[si]].index('partido')
            for r in erows[si + 1:]:
                if len(r) > pc and r[pc].strip():
                    key = r[pc].strip()
                    if key not in votes_by and key == 'EB-B' and 'EB' in votes_by:
                        key = 'EB'
                    seats_by[key] = seats_by.get(key, 0) + 1
        source_name = 'Gobierno Vasco · Open Data de procesos electorales (Euskadi)'
        source_url = 'https://hauteskundeak.euskadi.eus/informacion/descargas-de-ficheros-de-resultados-de-elecciones/webelec00-content/es/'
        official = official_all.get(str(year))
        if official:
            source_name, source_url = official['sourceName'], official['sourceUrl']
            census = official.get('census', census)
            votes_by.update(official.get('votes', {}))
        parties = []
        for acr, votes in votes_by.items():
            seats = seats_by.get(acr, 0)
            if seats == 0 and votes < valid * 0.01:
                continue
            parties.append({'acronym': acr, 'name': PV_NAMES.get(acr, acr), 'votes': votes,
                            'share': round(votes / valid * 100, 2), 'seats': seats, 'color': color_for(acr)})
        parties.sort(key=lambda p: (-p['seats'], -p['votes']))
        out.append({
            'id': f'pais-vasco-{year}', 'communitySlug': 'pais-vasco', 'communityName': 'País Vasco',
            'parliament': 'Parlamento Vasco', 'totalSeats': sum(p['seats'] for p in parties),
            'year': year, 'date': date, 'name': f'Elecciones al Parlamento Vasco {year}',
            'shortName': f'País Vasco {year}',
            'sourceName': source_name, 'sourceUrl': source_url,
            'census': census, 'voters': voters, 'turnout': round(voters / census * 100, 2),
            'partyVotes': sum(p['votes'] for p in parties), 'valid': valid, 'parties': parties,
        })
    return out

CAT_DIR = ROOT / 'scripts/data/autonomicas/cataluna'


def build_cataluna() -> list[dict]:
    """Parlament de Catalunya 1980-2024 desde los datos abiertos de la Generalitat
    (Transparència Catalunya · «Processos electorals»: votos, participación y convocatorias)."""
    if not CAT_DIR.exists():
        return []
    dates = {r['id_eleccio']: r['data_eleccio'][:10] for r in csv.DictReader(open(CAT_DIR / 'convocatories.csv', encoding='utf-8'))}
    part = {r['id_eleccio']: r for r in csv.DictReader(open(CAT_DIR / 'participacio.csv', encoding='utf-8'))}
    official_all = json.loads((CAT_DIR / 'oficial.json').read_text(encoding='utf-8'))
    by_el: dict[str, list[dict]] = {}
    for r in csv.DictReader(open(CAT_DIR / 'vots.csv', encoding='utf-8')):
        by_el.setdefault(r['id_eleccio'], []).append(r)
    out = []
    for eid, rows in by_el.items():
        pr = part[eid]
        year = int(eid[1:5])
        valid = int(pr['vots_valids'])
        census, voters = int(pr['cens_electoral']), int(pr['votants'])
        source_name = 'Generalitat de Catalunya · Dades obertes (Processos electorals)'
        source_url = 'https://analisi.transparenciacatalunya.cat/d/ntc4-rnwr'
        official = official_all.get(str(year))
        if official:
            source_name, source_url = official['sourceName'], official['sourceUrl']
            census = official.get('census', census)
        parties = []
        for r in rows:
            votes, seats = int(r['vots'] or 0), int(r['escons'] or 0)
            if seats == 0 and votes < valid * 0.01:
                continue
            acr = r['candidatura_sigles'].strip()
            color = color_for(acr)
            if color == '#525252' and r['candidatura_color'].startswith('#'):
                color = r['candidatura_color']
            parties.append({'acronym': acr, 'name': r['candidatura_denominacio'].strip(), 'votes': votes,
                            'share': round(votes / valid * 100, 2), 'seats': seats, 'color': color})
        parties.sort(key=lambda p: (-p['seats'], -p['votes']))
        out.append({
            'id': f'cataluna-{year}', 'communitySlug': 'cataluna', 'communityName': 'Cataluña',
            'parliament': 'Parlament de Catalunya', 'totalSeats': sum(p['seats'] for p in parties),
            'year': year, 'date': dates[eid], 'name': f'Elecciones al Parlament de Catalunya {year}',
            'shortName': f'Cataluña {year}',
            'sourceName': source_name, 'sourceUrl': source_url,
            'census': census, 'voters': voters, 'turnout': round(voters / census * 100, 2),
            'partyVotes': sum(int(r['vots'] or 0) for r in rows), 'valid': valid, 'parties': parties,
        })
    return out

CANTABRIA_DIR = ROOT / 'scripts/data/autonomicas/cantabria'
CANTABRIA_DATES = {
    1983: '1983-05-08', 1987: '1987-06-10', 1991: '1991-05-26', 1995: '1995-05-28', 1999: '1999-06-13',
    2003: '2003-05-25', 2007: '2007-05-27', 2011: '2011-05-22', 2015: '2015-05-24', 2019: '2019-05-26',
    2023: '2023-05-28',
}
CANTABRIA_NAMES = {
    'PP': 'Partido Popular', 'PSOE': 'Partido Socialista Obrero Español', 'PRC': 'Partido Regionalista de Cantabria',
    'AP-PDP-UL': 'Alianza Popular - PDP - Unión Liberal', 'CDS': 'Centro Democrático y Social',
    'UPCA': 'Unión para el Progreso de Cantabria', 'IU': 'Izquierda Unida', "C'S": 'Ciudadanos',
    'PODEMOS': 'Podemos', 'VOX': 'Vox',
}


def build_cantabria() -> list[dict]:
    """Parlamento de Cantabria 1983-2023 desde el ICANE (Instituto Cántabro de Estadística):
    «Elecciones autonómicas. Votos y escaños por partido político» y «Datos Elecciones Autonómicas».
    Votos válidos = votos totales - votos nulos (las columnas de partidos del ICANE no recogen todas las candidaturas menores)."""
    if not CANTABRIA_DIR.exists():
        return []
    dat = {r[0]: r for r in csv.reader(open(CANTABRIA_DIR / 'datos.csv', encoding='cp1252'), delimiter=';')}
    rows = list(csv.reader(open(CANTABRIA_DIR / 'votos-escanos.csv', encoding='cp1252'), delimiter=';'))
    head = rows[0]
    out = []
    for row in rows[1:]:
        year = int(row[0])
        d = dat[row[0]]
        census, blank, null = int(float(d[1])), int(float(d[2])), int(float(d[3]))
        voters = int(float(d[5]))
        valid = voters - null
        parties = []
        for i in range(1, len(head) - 1, 2):
            try:
                votes, seats = int(float(row[i] or 0)), int(float(row[i + 1] or 0))
            except ValueError:
                continue
            if votes == 0 and seats == 0:
                continue
            acr = head[i].split(' - ')[0]
            if seats == 0 and votes < valid * 0.01:
                continue
            parties.append({'acronym': acr, 'name': CANTABRIA_NAMES.get(acr, acr), 'votes': votes,
                            'share': round(votes / valid * 100, 2), 'seats': seats, 'color': color_for(acr)})
        parties.sort(key=lambda p: (-p['seats'], -p['votes']))
        out.append({
            'id': f'cantabria-{year}', 'communitySlug': 'cantabria', 'communityName': 'Cantabria',
            'parliament': 'Parlamento de Cantabria', 'totalSeats': sum(p['seats'] for p in parties),
            'year': year, 'date': CANTABRIA_DATES[year], 'name': f'Elecciones al Parlamento de Cantabria {year}',
            'shortName': f'Cantabria {year}',
            'sourceName': 'ICANE · Instituto Cántabro de Estadística (elecciones autonómicas)',
            'sourceUrl': 'https://datos.icane.es/en_GB/dataset/elecciones-regional',
            'census': census, 'voters': voters, 'turnout': round(voters / census * 100, 2),
            'partyVotes': sum(p['votes'] for p in parties), 'valid': valid, 'parties': parties,
        })
    return out

CYL_DIR = ROOT / 'scripts/data/autonomicas/castilla-y-leon'
CYL_DATES = {
    1983: '1983-05-08', 1987: '1987-06-10', 1991: '1991-05-26', 1995: '1995-05-28', 1999: '1999-06-13',
    2003: '2003-05-25', 2007: '2007-05-27', 2011: '2011-05-22', 2015: '2015-05-24', 2019: '2019-05-26',
    2022: '2022-02-13', 2026: '2026-03-15',
}
CYL_NAMES = {
    'PP': 'Partido Popular', 'PSOE': 'Partido Socialista Obrero Español', 'VOX': 'Vox', 'CS': 'Ciudadanos',
    'UPL': 'Unión del Pueblo Leonés', 'XAV': 'Por Ávila', 'SY': 'Soria ¡Ya!', 'IU': 'Izquierda Unida',
    'PODEMOS': 'Podemos', 'AP': 'Alianza Popular', 'CDS': 'Centro Democrático y Social', 'UCD': 'Unión de Centro Democrático',
}


def _cyl_key(label: str) -> str:
    """Une variantes de escritura de la misma candidatura (P.P., PP; P.S.O.E., PSOE; U.P.L., UPL...)."""
    key = re.sub(r"[^A-Z0-9ÁÉÍÓÚÑ]", '', label.upper())
    aliases = {'PSCLPSOE': 'PSOE', 'SORIAYA': 'SY', 'PPSO': 'SY', 'CS': 'CS', 'CSCIUDADANOS': 'CS'}
    return aliases.get(key, key)


def _cyl_int(x: str) -> int:
    x = x.strip().replace('.', '').replace(',', '')
    return int(x) if x.lstrip('-').isdigit() else 0


def _cyl_norm(text: str) -> str:
    import unicodedata
    return unicodedata.normalize('NFD', text).encode('ascii', 'ignore').decode().upper().strip()


def build_castilla_y_leon() -> list[dict]:
    """Cortes de Castilla y León 1983-2026. Votos y participación: ficheros oficiales por mesa de la Junta de
    Castilla y León (datosabiertos.jcyl.es). Los ficheros no incluyen escaños: se calculan por provincia con la
    regla D'Hondt, barrera del 3 % de los votos válidos provinciales y los procuradores por provincia de «Datos básicos»."""
    if not CYL_DIR.exists():
        return []
    quota: dict[tuple[str, str], int] = {}
    for r in list(csv.reader((CYL_DIR / 'datos-basicos.csv').read_bytes().decode('cp1252').splitlines(), delimiter=';'))[1:]:
        quota[(r[0], _cyl_norm(r[1]))] = int(r[3])
    for (y, prov), n in list(quota.items()):
        if y == '2022':
            quota[('2026', prov)] = n  # la distribución de procuradores no cambia en 2026
    out = []
    for year, date in CYL_DATES.items():
        raw = (CYL_DIR / f'{year}.csv').read_bytes()
        try:
            text = raw.decode('utf-8')
        except UnicodeDecodeError:
            text = raw.decode('cp1252')
        rows = list(csv.reader(text.splitlines(), delimiter=';'))
        head = {_cyl_norm(c.replace('\n', ' ')): i for i, c in enumerate(rows[0])}
        col = lambda *names: next(head[n] for n in names if n in head)
        i_prov, i_cen, i_vot = col('PROVINCIA'), col('CENSO'), col('TOTAL VOTANTES')
        i_nul, i_bla, i_par, i_mesa = col('VOTOS NULOS'), col('VOTOS BLANCO', 'VOTOS BLANCOS'), col('PARTIDO'), col('CODIGO DE MESA')
        last = len(rows[0]) - 1
        mesas: dict[str, tuple] = {}
        votes: dict[str, dict[str, int]] = {}
        labels: dict[str, dict[str, int]] = {}
        for r in rows[1:]:
            if len(r) <= last:
                continue
            prov = _cyl_norm(r[i_prov])
            mesas[r[i_mesa]] = (prov, _cyl_int(r[i_cen]), _cyl_int(r[i_vot]), _cyl_int(r[i_nul]), _cyl_int(r[i_bla]))
            key = _cyl_key(r[i_par])
            n = _cyl_int(r[last])
            votes.setdefault(prov, {})
            votes[prov][key] = votes[prov].get(key, 0) + n
            labels.setdefault(key, {})
            labels[key][r[i_par].strip()] = labels[key].get(r[i_par].strip(), 0) + n
        census = sum(m[1] for m in mesas.values())
        voters = sum(m[2] for m in mesas.values())
        blank = sum(m[4] for m in mesas.values())
        null = sum(m[3] for m in mesas.values())
        totals: dict[str, int] = {}
        seats: dict[str, int] = {}
        for prov, pv in votes.items():
            prov_blank = sum(m[4] for m in mesas.values() if m[0] == prov)
            prov_valid = sum(pv.values()) + prov_blank
            eligible = {k: v for k, v in pv.items() if v >= 0.03 * prov_valid and not k.startswith('ESCAOSENBLANCO')}
            got: dict[str, int] = {}
            for _ in range(quota[(str(year), prov)]):
                k = max(eligible, key=lambda k: eligible[k] / (got.get(k, 0) + 1))
                got[k] = got.get(k, 0) + 1
            for k, v in got.items():
                seats[k] = seats.get(k, 0) + v
            for k, v in pv.items():
                totals[k] = totals.get(k, 0) + v
        valid = sum(totals.values()) + blank
        parties = []
        for key, v in totals.items():
            st = seats.get(key, 0)
            if st == 0 and v < valid * 0.01:
                continue
            label = max(labels[key], key=labels[key].get)
            acr = re.sub(r'\.', '', label) if re.fullmatch(r'(?:[A-Za-z]\.)+', label) else label
            acr = {'PSOE': 'PSOE', 'PSOE ': 'PSOE'}.get(acr, acr)
            parties.append({'acronym': acr, 'name': CYL_NAMES.get(_cyl_key(acr), acr), 'votes': v,
                            'share': round(v / valid * 100, 2), 'seats': st, 'color': color_for(acr)})
        source_name = "Junta de Castilla y León · Datos abiertos (votos por mesa; escaños calculados con D'Hondt provincial)"
        source_url = 'https://datosabiertos.jcyl.es/'
        official = json.loads((CYL_DIR / 'oficial.json').read_text(encoding='utf-8')).get(str(year))
        if official:
            valid = official['valid']
            census = official['census']
            voters = valid + official['null']
            parties = [{**p, 'share': round(p['votes'] / valid * 100, 2), 'color': color_for(p['acronym'])}
                       for p in official['parties']]
            totals = {p['acronym']: p['votes'] for p in parties}
            source_name = official['sourceName']
            source_url = official['sourceUrl']
        parties.sort(key=lambda p: (-p['seats'], -p['votes']))
        out.append({
            'id': f'castilla-y-leon-{year}', 'communitySlug': 'castilla-y-leon', 'communityName': 'Castilla y León',
            'parliament': 'Cortes de Castilla y León', 'totalSeats': sum(p['seats'] for p in parties),
            'year': year, 'date': date, 'name': f'Elecciones a las Cortes de Castilla y León {year}',
            'shortName': f'Castilla y León {year}',
            'sourceName': source_name,
            'sourceUrl': source_url,
            'census': census, 'voters': voters, 'turnout': round(voters / census * 100, 2),
            'partyVotes': sum(totals.values()), 'valid': valid, 'parties': parties,
        })
    return out

# Licencia de reutilización y cita obligada de cada fuente (se muestran en la página de resultados).
DOWNLOADED_ON = '2026-12-07'
CC_BY_4 = {'name': 'CC BY 4.0', 'url': 'https://creativecommons.org/licenses/by/4.0/deed.es'}
SOURCE_LICENSES = {
    'aragon': {**CC_BY_4, 'attribution': 'Gobierno de Aragón · Open Data Aragón, licencia CC BY 4.0'},
    'castilla-y-leon': {**CC_BY_4, 'attribution': 'Junta de Castilla y León · Datos abiertos, licencia CC BY 4.0'},
    'navarra': {**CC_BY_4, 'attribution': 'Gobierno de Navarra · Open Data Navarra, licencia CC BY 4.0'},
    'pais-vasco': {'name': 'Open Data Euskadi (reconocimiento de autoría)',
                   'url': 'https://www.euskadi.eus/gobierno-vasco/-/informacion-legal-opendata/',
                   'attribution': 'Gobierno Vasco · Open Data Euskadi; se cita la fuente y la fecha de descarga'},
    'cataluna': {'name': "Llicència oberta d'ús d'informació - Catalunya",
                 'url': 'https://administraciodigital.gencat.cat/ca/dades/dades-obertes/informacio-practica/llicencies/',
                 'attribution': 'Generalitat de Catalunya · Dades obertes gencat, Subdirecció General de Processos Electorals i Democràcia Directa'},
    'cantabria': {'name': 'Reutilización con cita de la fuente',
                  'url': 'https://datos.icane.es/en_GB/dataset/elecciones-regional',
                  'attribution': 'ICANE · Instituto Cántabro de Estadística (datos.icane.es); el conjunto no declara una licencia concreta'},
}
# Ceuta y Melilla: datos de Infoelectoral (Ministerio del Interior), CC BY 4.0 según su aviso legal.
INFOELECTORAL_LICENSE = {'name': 'CC BY 4.0', 'url': 'https://creativecommons.org/licenses/by/4.0/deed.es',
                         'attribution': 'Ministerio del Interior · Infoelectoral, licencia CC BY 4.0'}
SOURCE_LICENSES['ceuta'] = INFOELECTORAL_LICENSE
SOURCE_LICENSES['melilla'] = INFOELECTORAL_LICENSE
# Andalucía 2026: CSV de resultadoseleccionesandalucia.es; su aviso legal da los contenidos con CC BY 3.0 ES.
# 2012-2022 salen del BOJA (acto oficial, ver abajo). 1982-2008 salen de las memorias del Parlamento, que no declaran
# licencia: no llevan ninguna y la página cita la fuente.
ANDALUCIA_OPEN_DATA_LICENSE = {'name': 'CC BY 3.0 ES', 'url': 'https://creativecommons.org/licenses/by/3.0/es/',
                               # El aviso legal pide esta fórmula, visible: «Información obtenida del Portal de la Junta de Andalucía».
                               'attribution': 'Información obtenida del Portal de la Junta de Andalucía (Resultados Elecciones Andalucía)'}
# Los resultados proclamados por una junta electoral y publicados en un boletín oficial (BOJA, BOCM, DOGV, DOG, DOGC, BOPV,
# BOCYL) son actos de un organismo público: no son objeto de propiedad intelectual (art. 13 de la Ley de Propiedad
# Intelectual). Se reutilizan libremente; se cita la junta y el boletín.
LPI_ART_13_URL = 'https://www.boe.es/buscar/act.php?id=BOE-A-1996-8930#a13'


def official_act_license(attribution: str) -> dict:
    return {'name': 'Acto oficial, sin propiedad intelectual (art. 13 LPI)', 'url': LPI_ART_13_URL, 'attribution': attribution}


BOCYL_LICENSE = official_act_license('Junta Electoral de Castilla y León · Boletín Oficial de Castilla y León')
MADRID_OPEN_DATA_LICENSE = {**CC_BY_4, 'attribution': 'Comunidad de Madrid · Portal de datos abiertos (Instituto de Estadística), licencia CC BY 4.0'}
GVA_OPEN_DATA_LICENSE = {**CC_BY_4, 'attribution': 'Generalitat Valenciana · Dades Obertes, licencia CC BY 4.0'}
# Proclamaciones publicadas en los boletines oficiales autonómicos (art. 13 LPI).
SOURCE_LICENSES['galicia'] = official_act_license('Xunta Electoral de Galicia · Diario Oficial de Galicia (DOG)')
SOURCE_LICENSES['madrid'] = official_act_license('Junta Electoral Provincial de Madrid · Boletín Oficial de la Comunidad de Madrid (BOCM)')
SOURCE_LICENSES['comunitat-valenciana'] = official_act_license('Junta Electoral de la Comunitat Valenciana · Diari Oficial de la Generalitat Valenciana (DOGV)')
SOURCE_LICENSES['extremadura'] = official_act_license('Junta Electoral de Extremadura · Diario Oficial de Extremadura (DOE)')
SOURCE_LICENSES['asturias'] = official_act_license('Junta Electoral del Principado de Asturias · Boletín Oficial del Principado de Asturias (BOPA)')
SOURCE_LICENSES['baleares'] = official_act_license('Junta Electoral de les Illes Balears · Butlletí Oficial de les Illes Balears (BOIB)')
SOURCE_LICENSES['canarias'] = official_act_license('Junta Electoral de Canarias · Boletín Oficial de Canarias (BOC)')
SOURCE_LICENSES['castilla-la-mancha'] = official_act_license('Junta Electoral de Castilla-La Mancha · Diario Oficial de Castilla-La Mancha (DOCM)')
SOURCE_LICENSES['murcia'] = official_act_license('Junta Electoral de la Región de Murcia · Boletín Oficial de la Región de Murcia (BORM)')
SOURCE_LICENSES['la-rioja'] = official_act_license('Junta Electoral de la Comunidad Autónoma de La Rioja · Boletín Oficial de La Rioja (BOR)')
BOA_LICENSE = official_act_license('Junta Electoral de Aragón · Boletín Oficial de Aragón (BOA)')
DOGC_LICENSE = official_act_license('Junta Electoral Central y juntas electorales provinciales · Diari Oficial de la Generalitat de Catalunya (DOGC)')
BOPV_LICENSE = official_act_license('Junta Electoral de la Comunidad Autónoma del País Vasco · Boletín Oficial del País Vasco (BOPV)')
BOJA_LICENSE = official_act_license('Junta Electoral de Andalucía · Boletín Oficial de la Junta de Andalucía (BOJA)')


def attach_license(el: dict) -> None:
    lic = SOURCE_LICENSES.get(el['communitySlug'])
    if el['communitySlug'] == 'andalucia' and el['sourceName'].startswith('Resultados Elecciones Andalucía'):
        lic = ANDALUCIA_OPEN_DATA_LICENSE
    if el['communitySlug'] == 'andalucia' and el['sourceName'].startswith('Junta Electoral de Andalucía'):
        lic = BOJA_LICENSE
    if el['communitySlug'] == 'madrid' and el['sourceName'].startswith('Comunidad de Madrid'):
        lic = MADRID_OPEN_DATA_LICENSE
    if el['communitySlug'] == 'comunitat-valenciana' and el['sourceName'].startswith('Generalitat Valenciana'):
        lic = GVA_OPEN_DATA_LICENSE
    if el['communitySlug'] == 'navarra' and el['sourceName'].startswith('Junta Electoral'):
        lic = official_act_license('Junta Electoral Provincial de Navarra · Parlamento Foral de Navarra')
    if lic is None:
        return
    if el['communitySlug'] == 'castilla-y-leon' and el['sourceName'].startswith('Junta Electoral'):
        lic = BOCYL_LICENSE
    if el['communitySlug'] == 'aragon' and el['sourceName'].startswith('Junta Electoral de Aragón'):
        lic = BOA_LICENSE
    if el['communitySlug'] == 'cataluna' and el['sourceName'].startswith(('Junta Electoral Central', 'Juntes electorals')):
        lic = DOGC_LICENSE
    if el['communitySlug'] == 'pais-vasco' and el['sourceName'].startswith('Junta Electoral de la Comunidad Autónoma del País Vasco'):
        lic = BOPV_LICENSE
    el['license'] = {'name': lic['name'], 'url': lic['url'], 'attribution': lic['attribution'], 'downloadedOn': DOWNLOADED_ON}


def main() -> None:
    elections = (
        [parse_andalucia_2026()]
        + build_andalucia_historical()
        + build_madrid()
        + build_comunitat_valenciana()
        + build_navarra()
        + build_from_oficial()
        + build_aragon()
        + build_pais_vasco()
        + build_cataluna()
        + build_cantabria()
        + build_castilla_y_leon()
        + build_autonomous_cities()
    )
    for el in elections:
        attach_license(el)
        attach_second_colors(el)
    elections.sort(key=lambda e: (e['date'], e['communitySlug']), reverse=True)

    catalog_entries = []
    for el in elections:
        is_rep = bool(el.get('repetition'))
        dir_seg = f"repeticion-{el['year']}" if is_rep else str(el['year'])
        href = (
            f"/repeticiones/{el['year']}/autonomicas/{el['communitySlug']}/resultados/"
            if is_rep
            else f"/{el['year']}/autonomicas/{el['communitySlug']}/resultados/"
        )
        summary_url = f"/archivo/autonomicas/{el['communitySlug']}/{dir_seg}/resumen.json"
        el['href'] = href
        el['summaryUrl'] = summary_url
        target = OUT_DIR / el['communitySlug'] / dir_seg / 'resumen.json'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(el, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        entry = {
            'id': el['id'],
            'communitySlug': el['communitySlug'],
            'communityName': el['communityName'],
            'parliament': el['parliament'],
            'totalSeats': el['totalSeats'],
            'year': el['year'],
            'date': el['date'],
            'name': el['name'],
            'shortName': el['shortName'],
            'turnout': el.get('turnout'),
            'valid': el['valid'],
            'partyVotes': el['partyVotes'],
            'sourceName': el['sourceName'],
            'sourceUrl': el['sourceUrl'],
            'href': href,
            'summaryUrl': summary_url,
            'top': [
                {
                    'label': p['acronym'],
                    'name': p['name'],
                    'votes': p['votes'],
                    'share': p['share'],
                    'seats': p.get('seats'),
                    'color': p['color'],
                }
                for p in el['parties'][:6]
            ],
            'partiesCount': len(el['parties']),
        }
        if is_rep:
            entry['repetition'] = True
        if el.get('yearLabel'):
            entry['yearLabel'] = el['yearLabel']
        catalog_entries.append(entry)

    (OUT_DIR / 'catalogo.json').write_text(
        json.dumps({'elections': catalog_entries}, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    by_comm: dict[str, int] = {}
    for e in elections:
        by_comm[e['communitySlug']] = by_comm.get(e['communitySlug'], 0) + 1
    print(f'Built {len(elections)} regional elections:', by_comm)


if __name__ == '__main__':
    main()
