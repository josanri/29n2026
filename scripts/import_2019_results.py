#!/usr/bin/env python3
"""Build the comparison data of the 23J (2023) results page: the November 2019 results.

Reads `.cache/interior/prov_2019/PROV_02_201911_1.xlsx` (Ministerio del Interior, Congress results by
constituency, stdlib only) and writes `src/data/2023/generales/resultados-previos.json`:

- `seats`: seats of each party in each constituency (`constituencySeatsPrevious`).
- `shares`: percentage of the valid votes (with blank votes) in each constituency (`constituencySharesPrevious`).
- `spainShares`: the same for Spain (`spainSharesPrevious`).
- `partySeats`: seats of each party in Spain (`seatsPrevious` of `resultsParties`).

The ids are the ids of `resultsParties` of `src/data/2023/generales/resultados.ts`. Sumar counts the lists that
joined it in 2023: Unidas Podemos (with its coalitions), Más País, Compromís, Més Esquerra and CHA. Navarra Suma
(UPN, PP and Cs) counts with UPN, like the 2026 comparison. Parties that are not in the catalogue are left out.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_2023_results import read_xlsx_rows  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
XLSX = ROOT / '.cache' / 'interior' / 'prov_2019' / 'PROV_02_201911_1.xlsx'
OUT = ROOT / 'src' / 'data' / '2023' / 'generales' / 'resultados-previos.json'

# Acronym in row 5 of the spreadsheet -> id in `resultsParties`.
PARTY_IDS = {
    'PSOE': 'psoe', 'PP': 'pp', 'VOX': 'vox',
    'PODEMOS-IU': 'sumar', 'ECP-GUANYEM EL CANVI': 'sumar', 'PODEMOS-EU': 'sumar',
    'MÁS PAÍS-EQUO': 'sumar', 'MÁS PAÍS': 'sumar', 'M PAÍS-CHA-EQUO': 'sumar',
    'MÉS COMPROMÍS': 'sumar', 'MÉS-ESQUERRA': 'sumar', 'CHA': 'sumar',
    'ERC-SOBIRANISTES': 'erc', 'JxCAT-JUNTS': 'junts', 'EAJ-PNV': 'pnv', 'EH Bildu': 'bildu',
    'BNG': 'bng', 'CCa-PNC-NC': 'cc', 'NA+': 'upn',
}
EXPECTED_SEATS = 350
EXPECTED_SUMAR = 38  # Unidas Podemos 35 + Más País 3 (the one of Compromís included)


def main() -> None:
    rows = read_xlsx_rows(XLSX)
    acronyms = rows[5]
    columns = {col: PARTY_IDS[a.strip()] for col, a in acronyms.items() if a.strip() in PARTY_IDS}
    missing = set(PARTY_IDS) - {a.strip() for a in acronyms.values()}
    if missing:
        raise KeyError(f'Acronyms not in the spreadsheet: {sorted(missing)}')

    seats: dict[str, dict[str, int]] = {}
    shares: dict[str, dict[str, float]] = {}
    votes_spain: dict[str, int] = {}
    valid_spain = 0
    party_seats: dict[str, int] = {}
    total_seats = 0
    for r in sorted(rows):
        row = rows[r]
        if r < 7 or 2 not in row or not row[2].strip().isdigit():
            continue
        code = row[2].strip().zfill(2)
        valid = int(float(row[13]))
        valid_spain += valid
        votes: dict[str, int] = {}
        won: dict[str, int] = {}
        for col, pid in columns.items():
            v, s = int(float(row.get(col, 0))), int(float(row.get(col + 1, 0)))
            votes[pid] = votes.get(pid, 0) + v
            won[pid] = won.get(pid, 0) + s
        # All the seats of the constituency, also those of parties that are not in the catalogue.
        total_seats += sum(int(float(v)) for k, v in row.items() if k >= 17 and k % 2 == 0)
        seats[code] = {k: v for k, v in sorted(won.items(), key=lambda kv: -kv[1]) if v > 0}
        shares[code] = {k: round(v / valid * 100, 2) for k, v in sorted(votes.items(), key=lambda kv: -kv[1]) if v > 0}
        for k, v in votes.items():
            votes_spain[k] = votes_spain.get(k, 0) + v
        for k, v in won.items():
            party_seats[k] = party_seats.get(k, 0) + v

    if len(seats) != 52 or total_seats != EXPECTED_SEATS:
        raise ValueError(f'Expected 52 constituencies and {EXPECTED_SEATS} seats, found {len(seats)} and {total_seats}')
    if party_seats.get('sumar') != EXPECTED_SUMAR:
        raise ValueError(f'Sumar baseline {party_seats.get("sumar")} != {EXPECTED_SUMAR}')

    data = {
        'seats': seats,
        'shares': shares,
        'spainShares': {k: round(v / valid_spain * 100, 2) for k, v in sorted(votes_spain.items(), key=lambda kv: -kv[1]) if v > 0},
        'partySeats': party_seats,
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('seats', party_seats)
    print('shares', data['spainShares'])


if __name__ == '__main__':
    main()
