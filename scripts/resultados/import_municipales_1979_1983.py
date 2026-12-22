"""Import the original Infoelectoral 1979 and 1983 municipal fixed-width DAT files."""

import json
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "public/archivo"
SOURCE = "https://github.com/JaimeObregon/infoelectoral/tree/main/files/municipales"


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def totals(row, census_at, vote_at, size):
    number = lambda at: int(row[at:at + size])
    census = number(census_at + size) or number(census_at)
    blank, nulls, votes = (number(vote_at + i * size) for i in range(3))
    return {"census": census, "voters": votes + blank + nulls, "valid": votes + blank, "blank": blank, "null": nulls}


def load_election(ym, date, national_municipalities):
    folder_name = f"04{ym}_MUNI"
    folder = ROOT / ".cache/interior" / folder_name
    suffix = "04" + ym[2:]

    def rows(prefix):
        return (folder / f"{prefix}{suffix}.DAT").read_text(encoding="latin-1").splitlines()

    names = {row[8:14]: row[14:64].strip() or row[64:214].strip() for row in rows("03")}
    places = {"99": {}}
    for row in rows("07"):
        province = row[11:13]
        if province != "99" or row[9:11] == "99":
            places[province] = {"code": province, "name": row[14:64].strip(), **totals(row, 77, 125, 8)}
    for row in rows("08"):
        province = row[11:13]
        if province == "99" and row[9:11] != "99":
            continue
        party = {"label": names[row[14:20]], "votes": int(row[20:28]), "seats": int(row[28:33])}
        places[province].setdefault("parties", []).append(party)
    for place in places.values():
        place["parties"] = sorted(place.get("parties", []), key=lambda party: -party["votes"])
        for party in place["parties"]:
            party["share"] = round(100 * party["votes"] / place["valid"], 2) if place["valid"] else 0

    municipalities = {}
    for prefix, name_at, census_at, vote_at, size in [("05", 18, 141, 189, 8), ("11", 16, 130, 148, 3)]:
        for row in rows(prefix):
            code = row[11:16]
            if not code.isdigit():
                continue
            municipalities[code] = {"code": code, "name": row[name_at:name_at + 100].strip(),
                                    **totals(row, census_at, vote_at, size), "parties": []}
    votes = defaultdict(dict)
    for prefix, code_at, party_at, vote_at, size in [("06", 9, 16, 22, 8), ("12", 9, 14, 20, 3)]:
        for row in rows(prefix):
            code = row[code_at:code_at + 5]
            party = row[party_at:party_at + 6]
            count = int(row[vote_at:vote_at + size])
            if code in municipalities and party in names and count:
                # File 12 repeats the list total on its candidate rows.
                votes[code][party] = count
    by_province = defaultdict(list)
    for code, municipality in sorted(municipalities.items()):
        municipality["parties"] = [[names[party], count] for party, count in sorted(votes[code].items(), key=lambda item: -item[1])]
        by_province[code[:2]].append(municipality)
    for code, municipality_rows in by_province.items():
        write(ARCHIVE / "municipales" / ym / "municipios" / f"{code}.json",
              {"ym": ym, "province": code, "areas": municipality_rows})
    national = places.pop("99")
    provinces = []
    for code, province in sorted(places.items()):
        provinces.append({**province, "municipalities": len(by_province[code])})
    year = int(ym[:4])
    source_url = f"{SOURCE}/{folder_name}"
    summary = {k: v for k, v in national.items() if k != "code"}
    summary.update(ym=ym, year=year, date=date, turnout=round(100 * national["voters"] / national["census"], 2),
                   municipalities=national_municipalities, municipalitiesWithData=len(municipalities),
                   provinces=provinces, sourceUrl=source_url)
    write(ARCHIVE / "municipales" / ym / "resumen.json", summary)
    return {**{k: summary[k] for k in ("ym", "date", "census", "voters", "valid", "turnout")},
            "kind": "municipales", "name": f"Elecciones municipales {year}", "shortName": f"Mun. {year}",
            "summaryUrl": f"/archivo/municipales/{ym}/resumen.json", "top": national["parties"][:5]}


def main():
    additions = [load_election("197904", "1979-04-03", 7870), load_election("198305", "1983-05-08", 7781)]
    catalog_path = ARCHIVE / "catalogo.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    keys = {(item["kind"], item["ym"]) for item in additions}
    existing = [item for item in catalog["elections"] if (item["kind"], item["ym"]) not in keys]
    for addition in reversed(additions):
        insert_at = next((i for i, item in enumerate(existing) if item["date"] < addition["date"]), len(existing))
        existing.insert(insert_at, addition)
    catalog["elections"] = existing
    catalog["count"] = len(existing)
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
