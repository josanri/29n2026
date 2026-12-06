"""Importa resultados de elecciones autonómicas desde CSV oficiales de datos abiertos.

Actualmente importa:
  - Andalucía (Parlamento de Andalucía, 2026): scripts/data/autonomicas/andalucia-2026.csv
    Fuente: https://resultadoseleccionesandalucia.es/

Escribe:
  - public/archivo/autonomicas/andalucia/2026/resumen.json
  - public/archivo/autonomicas/catalogo.json
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / 'scripts/data/autonomicas/andalucia-2026.csv'
OUT_DIR = ROOT / 'public/archivo/autonomicas'

PARTY_COLORS = {
    'PP': '#1d84ce',
    'PSOE-A': '#e30613',
    'VOX': '#63be21',
    'ADELANTE ANDALUCÍA': '#00c46b',
    'PORA': '#7a2c85',
    'SALF': '#111111',
    'PACMA': '#0bec52',
    'ANDALUCISTAS': '#16a34a',
    'ESCAÑOS EN BLANCO': '#000000',
    'FE DE LAS JONS': '#da141c',
    'MUNDO+JUSTO': '#0ea5e9',
}


def parse_party(raw: str) -> tuple[str, str]:
    if ' - ' in raw:
        acronym, name = raw.split(' - ', 1)
        return acronym.strip(), name.strip()
    return raw.strip(), raw.strip()


def color_for(acronym: str) -> str:
    key = acronym.upper().strip()
    for prefix, color in PARTY_COLORS.items():
        if key == prefix or key.startswith(prefix):
            return color
    return '#525252'


def main() -> None:
    parties = []
    with CSV_PATH.open(encoding='utf-8-sig', newline='') as handle:
        for row in csv.DictReader(handle):
            acronym, name = parse_party(row['Formación política'])
            votes = int(re.sub(r'[^\d]', '', row['Votos']))
            share = float(row['% Votos'].replace(',', '.').strip())
            parties.append({
                'acronym': acronym,
                'name': name,
                'votes': votes,
                'share': share,
                'color': color_for(acronym),
            })

    party_votes = sum(p['votes'] for p in parties)
    # Estimate valid votes from the top party's official share if not provided in CSV
    top = parties[0]
    valid_votes = round(top['votes'] / (top['share'] / 100)) if top['share'] > 0 else party_votes
    blank_votes = max(0, valid_votes - party_votes)

    resumen = {
        'communitySlug': 'andalucia',
        'communityName': 'Andalucía',
        'parliament': 'Parlamento de Andalucía',
        'totalSeats': 109,
        'year': 2026,
        'date': '2026-06-21',
        'name': 'Elecciones al Parlamento de Andalucía 2026',
        'shortName': 'Andalucía 2026',
        'sourceName': 'Resultados Elecciones Andalucía (datos abiertos)',
        'sourceUrl': 'https://resultadoseleccionesandalucia.es/',
        'partyVotes': party_votes,
        'valid': valid_votes,
        'blankEstimated': blank_votes,
        'parties': parties,
    }

    target = OUT_DIR / 'andalucia' / '2026' / 'resumen.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(resumen, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    catalogo = {
        'elections': [
            {
                'id': 'andalucia-2026',
                'communitySlug': resumen['communitySlug'],
                'communityName': resumen['communityName'],
                'parliament': resumen['parliament'],
                'year': resumen['year'],
                'date': resumen['date'],
                'name': resumen['name'],
                'shortName': resumen['shortName'],
                'valid': resumen['valid'],
                'partyVotes': resumen['partyVotes'],
                'sourceName': resumen['sourceName'],
                'sourceUrl': resumen['sourceUrl'],
                'summaryUrl': '/archivo/autonomicas/andalucia/2026/resumen.json',
                'top': [
                    {
                        'label': p['acronym'],
                        'name': p['name'],
                        'votes': p['votes'],
                        'share': p['share'],
                        'color': p['color'],
                    }
                    for p in parties[:6]
                ],
                'partiesCount': len(parties),
            }
        ]
    }
    (OUT_DIR / 'catalogo.json').write_text(json.dumps(catalogo, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Andalucía 2026: {len(parties)} candidaturas, {party_votes:,} votos a candidaturas -> {target}')


if __name__ == '__main__':
    main()
