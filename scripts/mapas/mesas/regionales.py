"""Publish polling-station CSVs from regional electoral archives."""

import csv
import gzip
import io
import json
import re
import unicodedata
import zipfile
from pathlib import Path

from resultados import Catalog


ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / ".cache/autonomicas/mesas"
PUBLIC = ROOT / "public"
RESULTS = PUBLIC / "mapas/mesas-regionales"
WORK = ROOT / ".cache/mapa-mesas/trabajo"
PROVINCES = {"BIZKAIA": "48", "GIPUZKOA": "20"}


def normalize(value):
    return re.sub(r"[^A-Z0-9]", "", unicodedata.normalize("NFKD", value.upper()))


def number(value):
    return int(value.strip().replace(".", "") or "0")


def decode(raw):
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252")


def read_mesas(path, summary):
    with zipfile.ZipFile(path) as archive:
        filename = next(name for name in archive.namelist() if Path(name).name.lower().startswith("mes"))
        raw = archive.read(filename)
    content = decode(raw)
    delimiter = ";" if ";" in content.splitlines()[0] else ","
    records = list(csv.reader(io.StringIO(content), delimiter=delimiter))
    header_row = next(i for i, record in enumerate(records) if record and record[0] == "TH")
    header = [normalize(name) for name in records[header_row]]
    municipality, district, section, station = map(header.index, ("CODMUNICIPIO", "DISTRITO", "SECCION", "MESA"))
    census, voters, blank, nulls = (header.index(name) for name in ("CENSO", "VOTOS" if "VOTOS" in header else "VOTANTES", "BLANCOS", "NULOS"))
    first_party = next(i + 1 for i, name in enumerate(header) if name.startswith("ABSTENCION"))
    if "VCANDIDATURAS" in header:
        party_columns = [(i, records[header_row - 1][i]) for i in range(first_party, len(header), 3)]
    else:
        party_columns = list(enumerate(records[header_row][first_party:], first_party))
    parties = {normalize(p["acronym"]): p for p in summary["parties"]}
    palette = []
    for i, (_, acronym) in enumerate(party_columns):
        party = parties.get(normalize(acronym), {})
        palette.append({"id": f"{normalize(acronym).lower()}-{i}", "a": acronym, "n": party.get("name", acronym),
                        "c": party.get("color", "#9c7a5b")})

    sections = {}
    seen = set()
    for record in records[header_row + 1:]:
        if not record or not record[0]:
            continue
        province_name = normalize(record[0])
        province = "01" if "LAVA" in province_name or "ARABA" in province_name else PROVINCES[province_name]
        subcode = re.fullmatch(r"(\d+)([A-Z]?)", record[section].strip().upper())
        if not subcode:
            raise ValueError(f"{path.name}: invalid section {record[section]!r}")
        code = f"{province}{number(record[municipality]):03}{number(record[district]):02}{int(subcode[1]):03}"
        label = f"{subcode[2]}{record[station].strip()}"
        if (code, label) in seen:
            raise ValueError(f"{path.name}: duplicate polling station {code} {label}")
        seen.add((code, label))
        votes = [(i, number(record[col])) for i, (col, _) in enumerate(party_columns) if col < len(record) and number(record[col])]
        row = (label, number(record[census]), number(record[voters]), number(record[blank]), number(record[nulls]), votes)
        sections.setdefault(code, []).append(row)
    return sections, palette


def read_catalunya(path, summary):
    with zipfile.ZipFile(path) as archive:
        votes_name = next(name for name in archive.namelist() if "-Vots-" in name)
        turnout_name = next(name for name in archive.namelist() if "-Participaci" in name)
        votes = list(csv.DictReader(io.StringIO(archive.read(votes_name).decode("utf-8-sig").lstrip("\ufeff")), delimiter=";"))
        turnout = list(csv.DictReader(io.StringIO(archive.read(turnout_name).decode("utf-8-sig").lstrip("\ufeff")), delimiter=";"))
    parties = {normalize(p["acronym"]): p for p in summary["parties"]}
    palette = []
    party_index = {}

    def key(row):
        section = row["Secció"].strip()
        match = re.fullmatch(r"(\d+)([A-Za-z]?)", section)
        return (f"{int(row['Codi Municipi']):05}{int(row['Districte']):02}{int(match[1]):03}",
                f"{match[2].upper()}{row['Mesa'].strip()}")

    votes_by_mesa = {}
    for row in votes:
        count = number(row["Vots"])
        if not count:
            continue
        if "Opció" in row:
            acronym = row["Opció"].strip()
            name = acronym
        else:
            acronym, name = (row["Sigles Candidatura"].strip(), row["Nom Candidatura"].strip())
        if (acronym, name) not in party_index:
            party = parties.get(normalize(acronym), {})
            party_index[(acronym, name)] = len(palette)
            palette.append({"id": f"{normalize(acronym).lower()}-{len(palette)}", "a": acronym, "n": name,
                            "c": party.get("color", "#9c7a5b")})
        votes_by_mesa.setdefault(key(row), []).append((party_index[(acronym, name)], count))

    sections = {}
    seen = set()
    for row in turnout:
        code, label = key(row)
        if (code, label) in seen:
            raise ValueError(f"{path.name}: duplicate polling station {code} {label}")
        seen.add((code, label))
        nulls = number(row["Vots nuls"])
        presented = row.get("Participació 20:00")
        voters = number(presented) if presented else number(row["Vots vàlids"]) + nulls
        sections.setdefault(code, []).append((label, number(row["Cens"]), voters,
                                             number(row["Vots en blanc"]), nulls,
                                             votes_by_mesa.pop((code, label), [])))
    if votes_by_mesa:
        raise ValueError(f"{path.name}: {len(votes_by_mesa)} mesas with votes and no turnout row")
    return sections, palette


def read_historical_municipal(ym, summary):
    palette_summary = {"parties": [{"acronym": p["label"]} for p in summary["parties"]]}
    suffix = ym[:4][-2:]
    basque, palette = read_mesas(RAW / "euskadi" / f"M{suffix}_c.zip", palette_summary)
    catalan, cat_palette = read_catalunya(RAW / "catalunya" / f"M{ym[:4]}1_ME.zip", palette_summary)
    for party in palette:
        party["id"] = "euskadi-" + party["id"]
    for party in cat_palette:
        party["id"] = "cataluna-" + party["id"]
    offset = len(palette)
    for section, rows in catalan.items():
        basque[section] = [(*row[:5], [(i + offset, votes) for i, votes in row[5]]) for row in rows]
    palette += cat_palette
    colors = Catalog(str(WORK.parent / "catalogo.json"))
    for party in palette:
        _, _, party["c"], local = colors.resolve(party["a"], ym, False, party["n"])
        if local:
            party["local"] = 1
    return basque, palette


def read_valencia(path, summary):
    with io.StringIO(decode(path.read_bytes())) as file:
        delimiter = ";" if ";" in file.readline() else ","
        file.seek(0)
        reader = csv.DictReader(file, delimiter=delimiter)
        modern = "Codimuni" in reader.fieldnames
        location = ("Codimuni", "Districte", "Secció", "Mesa") if modern else ("COD_MUNICIPIO", "DISTRITO", "SECCION", "MESA")
        turnout = ("CENS", "VOTANTS", "V_BLANC", "V_NULS") if modern else ("CENSO", "VOTANTES", "BLANCOS", "NULOS")
        candidates = ("SIGLES_CANDIDATURA", "DESC_CANDIDATURA", "V_CAND") if modern else ("CANDIDATO_SIGLAS", "CANDIDATO_DESC", "VOTOS")
        parties = {normalize(p["acronym"]): p for p in summary["parties"]}
        palette = []
        party_index = {}
        stations = {}
        for row in reader:
            municipality, district, section, label = (row[field].strip() for field in location)
            if not (municipality.isdigit() and district.isdigit() and section.isdigit() and label):
                continue
            code = f"{int(municipality):05}{int(district):02}{int(section):03}"
            if code[:2] not in {"03", "12", "46"} or not int(district) or not int(section):
                continue
            figures = tuple(number(row[field]) for field in turnout)
            saved, votes = stations.setdefault((code, label), (figures, {}))
            if figures != saved:
                raise ValueError(f"{path.name}: inconsistent polling-station totals for {code} {label}")
            acronym, name, count = (row[field].strip() for field in candidates)
            if not number(count):
                continue
            if (acronym, name) not in party_index:
                party = parties.get(normalize(acronym), {})
                party_index[(acronym, name)] = len(palette)
                palette.append({"id": f"{normalize(acronym).lower()}-{len(palette)}", "a": acronym, "n": name,
                                "c": party.get("color", "#9c7a5b")})
            party = party_index[(acronym, name)]
            votes[party] = votes.get(party, 0) + number(count)
    sections = {}
    for (code, label), (figures, votes) in stations.items():
        sections.setdefault(code, []).append((label, *figures, list(votes.items())))
    return sections, palette


def read_andalucia(path, summary):
    import xlrd

    manifest = json.loads((path / "sources.json").read_text(encoding="utf-8"))
    if {source["code"] for source in manifest} != {"04", "11", "14", "18", "21", "23", "29", "41"}:
        raise ValueError("Andalucía 2026: expected the official workbook from each of the eight provinces")
    parties = {normalize(p["acronym"]): p for p in summary["parties"]}
    palette = []
    party_index = {}
    sections = {}
    stations = set()
    for source in manifest:
        sheet = xlrd.open_workbook(str(path / source["file"])).sheet_by_name("Mesas")
        header = sheet.row_values(0)
        first_party = header.index("Votos Blancos") + 1
        columns = []
        for acronym in header[first_party:]:
            key = normalize(acronym)
            if key not in party_index:
                party = parties.get(key, {})
                party_index[key] = len(palette)
                palette.append({"id": key.lower(), "a": party.get("acronym", acronym), "n": party.get("name", acronym),
                                "c": party.get("color", "#9c7a5b")})
            columns.append(party_index[key])

        for row_no in range(1, sheet.nrows):
            row = sheet.row_values(row_no)
            if row[0] == "Total":
                continue
            province, municipality = (int(row[header.index(field)]) for field in ("Codcir", "Codmun"))
            if municipality == 990:  # Votes from residents abroad have no census section.
                continue
            if f"{province:02}" != source["code"]:
                raise ValueError(f"{source['file']}: unexpected constituency {province}")
            district, section, label = re.fullmatch(r"(\d+)-(\d+[A-Z]?)-([A-Z0-9]+)", row[header.index("Mesa")]).groups()
            split_suffix = section[-1] if section[-1].isalpha() else ""
            code = f"{province:02}{municipality:03}{int(district):02}{int(section.rstrip(split_suffix)):03}"
            label = split_suffix + label
            if (code, label) in stations:
                raise ValueError(f"{source['file']}: duplicate polling station {code} {label}")
            stations.add((code, label))
            census, voters, blanks, nulls = (int(row[header.index(field)]) for field in
                                              ("Censo Total", "Votos Totales", "Votos Blancos", "Votos Nulos"))
            votes = [(index, int(count)) for index, count in zip(columns, row[first_party:]) if count]
            if voters != blanks + nulls + sum(count for _, count in votes):
                raise ValueError(f"{source['file']}: inconsistent vote totals for {code} {label}")
            sections.setdefault(code, []).append((label, census, voters, blanks, nulls, votes))
    return sections, palette


def sources(elections):
    for folder, slug, label, publisher, read in [
        ("euskadi", "pais-vasco", "Parlamento Vasco", "Gobierno Vasco", read_mesas),
        ("catalunya", "cataluna", "Parlament de Catalunya", "Generalitat de Catalunya", read_catalunya),
        ("valencia", "comunitat-valenciana", "Les Corts Valencianes", "Generalitat Valenciana", read_valencia),
    ]:
        manifest = RAW / folder / "sources.json"
        if not manifest.exists():
            continue
        for source in json.loads(manifest.read_text(encoding="utf-8")):
            if folder == "euskadi":
                if source["name"] == "REFERENDUM ESTATUTO 1979":
                    item = {"id": "referendum-pais-vasco-1979", "date": "1979-10-25", "year": 1979}
                    yield item, "Referéndum del Estatuto del País Vasco", publisher, source, RAW / folder / source["file"], read
                    continue
                if not source["name"].startswith("PARLAMENTO VASCO "):
                    continue
                year = int(source["name"].split()[-1])
            elif folder == "catalunya":
                if not source["codi"].startswith("A"):
                    if source["codi"] == "R20061":
                        item = {"id": "referendum-cataluna-2006", "date": "2006-06-18", "year": 2006}
                        yield item, "Referéndum del Estatuto de Cataluña", publisher, source, RAW / folder / source["file"], read
                    elif source["codi"] == "R19791":
                        item = {"id": "referendum-cataluna-1979", "date": "1979-10-25", "year": 1979, "parcial": True}
                        yield item, "Referéndum del Estatuto de Cataluña", publisher, source, RAW / folder / source["file"], read
                    continue
                year = int(source["codi"][1:5])
            else:
                year = source["year"]
            item = elections.get((slug, year))
            if item:
                yield item, label, publisher, source, RAW / folder / source["file"], read

    for ym, date in [("197904", "1979-04-03"), ("198305", "1983-05-08")]:
        summary_url = f"/archivo/municipales/{ym}/resumen.json"
        if (PUBLIC / summary_url.lstrip("/")).exists():
            item = {"id": f"municipales-{ym}", "year": int(ym[:4]), "date": date, "summaryUrl": summary_url, "tipo": "04"}
            yield (item, "Municipales (cobertura parcial)", "Gobierno Vasco y Generalitat de Catalunya",
                   {}, ym, read_historical_municipal)
    if (RAW / "andalucia/sources.json").exists() and ("andalucia", 2026) in elections:
        yield (elections[("andalucia", 2026)], "Parlamento de Andalucía", "Junta de Andalucía",
               {"href": "https://resultados.eleccionesparlamentoandalucia2026.es/es/descargas"}, RAW / "andalucia", read_andalucia)


def main():
    catalog = json.loads((PUBLIC / "archivo/autonomicas/catalogo.json").read_text(encoding="utf-8"))
    elections = {(item["communitySlug"], item["year"]): item for item in catalog["elections"]}
    geometry = {}
    for folder in (PUBLIC / "mapas/mesas/geometria").glob("geo-*"):
        year = int(folder.name.rsplit("-", 1)[1])
        geometry[year] = {line.split()[0] for line in (WORK / f"codigos-ine-{year}.txt").read_text().splitlines()}

    (RESULTS / "elecciones").mkdir(parents=True, exist_ok=True)
    index = []
    for item, label, publisher, source, path, read in sources(elections):
        year = item["year"]
        if "summaryUrl" in item:
            summary = json.loads((PUBLIC / item["summaryUrl"].lstrip("/")).read_text(encoding="utf-8"))
        else:
            summary = {"parties": [{"acronym": "Sí", "color": "#208353"}, {"acronym": "No", "color": "#bd483e"}]}
        sections, parties = read(path, summary)
        census = {section: sum(row[1] for row in rows) for section, rows in sections.items()}
        matched = {year: sum(census[code] for code in census.keys() & codes) for year, codes in geometry.items()}
        geometry_year = max(matched, key=lambda candidate: (matched[candidate], -abs(candidate - year)))
        towns = {section[:5] for section in sections}
        title = f"{label} · {year}"
        index.append({"id": item["id"], "titulo": title, "tipo": label, "seccionado": geometry_year,
                      "geometria": f"geo-{geometry_year}", "cobertura": round(100 * matched[geometry_year] / sum(census.values()), 1),
                      "sinFila": sorted(code for code in geometry[geometry_year] - sections.keys() if code[:5] in towns),
                      "sourceName": publisher, "sourceUrl": source.get("href"),
                      **({"parcial": True} if item.get("parcial") else {})})
        data = {"formato": "electosfera-mesas/2", "id": item["id"], "tipo": item.get("tipo", "05" if "summaryUrl" in item else "01"), "tipoNombre": label,
                "periodo": item["date"][:7].replace("-", ""), "titulo": title, "partidos": parties,
                "s": sorted(sections), "ms": [], "l": [], "c": [], "v": [], "b": [], "n": [], "o": [], "pv": []}
        for section in data["s"]:
            data["ms"].append(len(sections[section]))
            for label, electors, voters, blank, nulls, votes in sorted(sections[section]):
                for key, value in zip(("l", "c", "v", "b", "n", "o"), (label, electors, voters, blank, nulls, len(votes))):
                    data[key].append(value)
                for i, count in votes:
                    data["pv"].extend((i, count))
        output = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
        (RESULTS / "elecciones" / f"{item['id']}.json.gz").write_bytes(gzip.compress(output, mtime=0))
        print(f"{item['id']}: {len(data['l'])} mesas, {index[-1]['cobertura']} % del censo cartografiado")
    (RESULTS / "elecciones/index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
