"""Saca las candidaturas de 1977 del BOE del 20 de mayo de 1977 (anuncios de las Juntas Electorales Provinciales).

Cada Junta publicó su lista con su propio formato: con o sin números de lista, con o sin título «CONGRESO»/«SENADO»,
con las personas numeradas o sin numerar. El lector usa reglas generales y un perfil por provincia (PROFILES).
Uso: python scripts/extract_candidaturas_1977.py <pdf> [codigo-de-provincia ...]
Con códigos, solo imprime esas provincias (para revisarlas); sin códigos, escribe el JSON entero.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_candidaturas_1977_79 import PROVINCES, clean_name, is_upper, join, read_lines, resolve_province  # noqa: E402
from extract_candidaturas_pdf import congress_seats, norm  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PERSON = re.compile(
    r"^\W{0,4}(?:N[uú]mero\s*\d{1,2}\W{0,5})?(?:[\dílIL]{1,2}\W{0,5})?\W{0,3}(?:(?:Diputado|Senador|Candidato)?\s*(?:suplentes?|sustituto|titular)\s*:?\s*)?(?:D[oó]n|Do[ñn]a|Dofia|Dona|Dpn|Dor\b|Dp[ñn]a)\b",
    re.I,
)
PERSON_NUM = re.compile(r"^\W{0,3}\d{1,2}\W{1,5}(?:D\w{0,3}|\w\)\w{2})\s+[A-ZÁÉÍÓÚÑ]")


def is_person(line):
    return bool(PERSON.match(line) or PERSON_NUM.match(line))


SUPLENTE_PERSON = re.compile(r"(?:suplentes?|sustituto)\s*:", re.I)
CHAMBER = re.compile(r"^\W{0,3}(?:[A-B]\)\s*)?(?:PARA\s+EL\s+)?(CONGRES\w*|SENAD\w*|SE.ADO|Congreso|Senadores|Senado)\b")
SUPLENTES_TITLE = re.compile(r"^(?:Candidatos?\s+)?Sup[a-z]{2,6}s?\.?:?$", re.I)
CLOSER = re.compile(r"^(?:Y\s+)?[Pp]ara\s+(?:que|su|su\b)|^Certifico\b|^Lo que|^Y en cumplimiento|^[A-ZÁÉÍÓÚa-záéíóú]+,\s+\d{1,2}\s+de\s+mayo\s+de\s+1977")
PARTYISH = re.compile(r"PARTIDO|ALIANZA|UNION|UNIÓN|FEDERACION|AGRUPACION|CANDIDATURA|COALICION|FRENTE|FALANGE|REFORMA|MOVIMIENTO|UNIDAD|BLOQUE|IZQUIERDA|DEMOCRA|INDEPENDIENTE", re.I)
SKIP = re.compile(r"^(?:\W*|OTROS ANUNCIOS|JUNTAS ELECTORALES|PROVINCIALES|Candidaturas definitivamente.*|\d{4,5}|.*B\. ?O\. del E.*|\d{1,2}\s+mayo\s+1977)$")
PROFILES = {"08": {"prose": True}, "34": {"prose": True}, "07": {"individuals": True}, "05": {"senate_marker": "Generales al Senado", "individuals": True}, "31": {"individuals": True}, "14": {"cert": True}, "12": {"senate_marker": "Senado las siguientes candidaturas"}, "51": {"reset_chamber": True}, "32": {"individuals": True, "surname": True}, "09": {"individuals": True}}  # ajustes a mano por provincia
PROSE_START = re.compile(r"^\W{0,3}(?:\d{1,2}\W{0,6})?(?:Lista\s+n[úu]mero|Candidatura\s+registrada|Candidatura\s+n[úu]mero|Candidatura\s+presentada)", re.I)


def party_name(text):
    text = re.sub(r"^(?:CANDIDATURA\s+PRESENTADA\s+POR\s+(?:LA\s+|EL\s+)?(?:COALICION\s+ELECTORAL\s+)?)", "", text)
    text = re.sub(r"^\W{0,4}(?:(?:LISTA\s+)?N[UÚ]M(?:ERO|\.)?\s*)?(?:\d{1,2}|[Bb]|[a-z]\))?\W{0,5}(?:a\s)?", "", text)
    text = re.sub(r"^(?:[A-ZÍÚ]{1,3}\.?\s+)?(?:(?:DE\.\s+DIPUTADOS\s+)?LISTA\s+)?(?:N[UJÚÍ]+M(?:ERO|\.)?|[A-ZÍÓ]{0,2}M?ERÓ?)\s*\d{1,2}\W{0,3}\s*", "", text)
    text = re.sub(r"^(?:\d{1,2}\W{0,3}\s+)", "", text)
    text = re.sub(r"^(?:por\s+|La\s+presentada\s+por\s*(?:el\s+|la\s+|\W+la\s+)?|PO\s+)", "", text)
    text = re.sub(r"^F?[ÍI]UMERO\s*\d{1,2}\W{0,3}\s*", "", text)
    return text


def parse_barcelona(lines):
    """Barcelona: el Congreso lleva el partido antes de las personas; el Senado lo lleva después."""
    text = re.sub(r"\s+", " ", " ".join(lines).replace("­ ", "").replace("­", ""))
    cut = text.find("para la constitución del SENADO")
    congress, senate = text[:cut], text[cut:]
    people = re.compile(r"(?:(?<=\s)|^)\d{1,2}\s*[.,]\s*(?:Don|Doña|Dofia)\s+(.+?)(?=\s+\d{1,2}\s*[.,]\s*(?:Don|Doña|Dofia)\s|\s+(?:Integrantes\s+de\s+la\s+)?[Cc]andidatura\s|\s+Lo inserto|$)")
    label = re.compile(r"(?:Integrantes\s+de\s+la\s+)?[Cc]andidatura\s+(?:registrada|presentada)\s+con\s+\S{1,3}\s*n[úu]mero\s+-?(\S+?)(?:,|\s+y\b|\s+v\b|\.)\s*(.*?)(?=\s+\d{1,2}\s*[.,]\s*(?:Don|Doña)|\s+(?:Integrantes\s+de\s+la\s+)?[Cc]andidatura\s+(?:registrada|presentada)|\s+Lo inserto|$)")

    def name_of(rest):
        rest = re.sub(r"\s+", " ", rest)
        m = re.search(r"denominada\s+(.+?)\s*,\s*propuesta", rest) or re.search(r"propuesta por\s+(?:el\s+|la\s+|los\s+)?(?:partido\s+|Partido\s+)?(?:coalición electoral\s+|COALICION ELECTORAL\s+|COALICION\s+)?(.+?)(?:,\s*integrada|\.\s*$|$)", rest)
        name = (m.group(1) if m else rest).strip(" .,;:«»\"")
        return name or "Agrupación de electores"

    out = []

    def person_list(chunk):
        return [clean_name(m.group(1).rstrip(". ")) for m in people.finditer(chunk)]

    # Congreso: etiqueta, luego personas.
    starts = list(label.finditer(congress))
    for i, m in enumerate(starts):
        end = starts[i + 1].start() if i + 1 < len(starts) else len(congress)
        chunk = congress[m.start():end]
        names = person_list(chunk)
        if names:
            out.append(("Congreso", name_of(m.group(2) if m.group(2) else chunk[: chunk.find("candidatos")]), names))
    # Senado: personas, luego etiqueta.
    pos = 0
    for m in label.finditer(senate):
        names = person_list(senate[pos:m.start()])
        pos = m.end()
        if names:
            out.append(("Senado", name_of(m.group(2)), names))
    return out


def parse_province(code, lines):
    if code == "08":
        candidacies, orden = [], {}
        for camara, party, names in parse_barcelona(lines):
            orden[camara] = orden.get(camara, 0) + 1
            people = [{"numero": i, "nombre": n} for i, n in enumerate(names, 1)]
            c = {"circunscripcion": PROVINCES["08"][0], "camara": camara, "orden": orden[camara], "partido": party, "titulares": people, "suplentes": []}
            if camara == "Senado":
                for p in people:
                    p["suplentes"] = []
            else:
                want = congress_seats("1977").get("08")
                c["suplentes"] = people[want:]
                c["titulares"] = people[:want]
                for i, p in enumerate(c["suplentes"], 1):
                    p["numero"] = i
            candidacies.append(c)
        return candidacies
    return parse_province_general(code, lines)


def parse_province_general(code, lines):
    profile = PROFILES.get(code, {})
    prose = bool(profile.get("prose"))
    last_party = ""
    chamber = "Congreso"
    candidacies, cur = [], None
    party_parts, person_parts = [], []
    mode = "idle"
    suplentes = False
    person_is_suplente = False
    individuals = bool(profile.get("individuals"))
    cert = bool(profile.get("cert"))
    cert_buf = []
    island = None
    ind = {}

    def flush_person():
        nonlocal person_parts
        if individuals and chamber == "Senado" and person_parts:
            raw = re.sub(r"\s+", " ", join(person_parts))
            if re.search(r"Presidente de la|Secretario", raw):
                person_parts = []
                return
            m = re.match(r"^(.*?),\s*presentad[oa]\s+por\s+(?:el\s+|la\s+)?(.+)$", raw) or re.match(r"^(.*?)(?:\s*\.?\s*[—–]+\s*|\s*\()(.+)$", raw)
            name, party = (m.group(1), m.group(2)) if m else (raw, "")
            if not m and len(person_parts) >= 2:
                name, party = person_parts[0], join(person_parts[1:])
            sm = re.match(r"^([^,]+),\s*([^.—–]+?)\s*\.?\s*[—–-]+\s*Presentad.*\(([^()]+)\)\.?$", raw)
            if sm:
                name, party = f"{sm.group(2)} {sm.group(1)}", sm.group(3)
            party = party.strip(" .,;:")
            while party.count(")") > party.count("("):
                party = party[: party.rfind(")")].strip(" .,;:")
            name = clean_name(name)
            if name:
                ind.setdefault((island, party), []).append(name)
            person_parts = []
            return
        if cur is not None and person_parts:
            name = clean_name(re.sub(SUPLENTE_PERSON, "", join(person_parts)))
            if name:
                target = cur["suplentes"] if (suplentes or person_is_suplente) else cur["titulares"]
                person = {"numero": len(target) + 1, "nombre": name}
                if cur["camara"] == "Senado" and target is cur["titulares"]:
                    person["suplentes"] = []
                target.append(person)
        person_parts = []

    def flush_party():
        nonlocal party_parts, last_party
        if cur is not None and party_parts:
            text = re.sub(r"\s+", " ", join(party_parts)).strip(" .,;:-")
            quoted = re.search(r"[«\"“](.+?)[»\"”]", text)
            proposed = re.search(r"propuesta por (?:el |la |los )?(.+?),?\s+inte", text)
            if prose:
                text = quoted.group(1) if quoted else proposed.group(1) if proposed else text
            cur["partido"] = text.strip(" .,;:-")
            last_party = cur["partido"]
        party_parts = []

    queue = list(lines)
    queue.reverse()
    while queue:
        line = queue.pop()
        if SKIP.match(line):
            continue
        marker = profile.get("senate_marker")
        if marker and chamber == "Congreso" and re.search(marker, line):
            flush_person(); flush_party()
            chamber, cur, mode, suplentes = "Senado", None, "idle", False
            continue
        heading = CHAMBER.match(line)
        if heading and (heading.group(1).isupper() or len(line) < 20) and (len(line) < 40 or heading.end() < len(line) - 5 and len(line) < 70):
            rest = re.sub(r"^\s*(?:DE\s+(?:LOS\s+)?DIPUTADOS|DE\s+LA\s+REP[ÚU]BLICA)?\W*", "", line[heading.end():])
            line = line[: heading.end()]
            if len(rest) > 5:
                queue.append(rest)
            flush_person(); flush_party()
            if cert and heading.group(1).upper().startswith("CONGRES"):
                quoted = re.search(r"[«“\"](.+?)[»”\"]", re.sub(r"\s+", " ", join(cert_buf)))
                if quoted:
                    last_party = quoted.group(1).strip(" .,;:")
                cert_buf = []
            chamber = "Senado" if heading.group(1).upper().startswith("SE") else "Congreso"
            if cur is not None and not cur["titulares"] and not prose:
                cur["camara"] = chamber
            else:
                cur, mode = None, "idle"
            suplentes = False
            continue
        if cert and mode == "idle" and not CLOSER.match(line) and not is_person(line):
            cert_buf.append(line)
        if CLOSER.match(line):
            flush_person(); flush_party()
            cur, mode, suplentes = None, "idle", False
            if cert:
                cert_buf = []
            continue
        if SUPLENTES_TITLE.match(line):
            flush_person()
            suplentes = True
            continue
        m = re.match(r"^\W*\(?\s*Distrito\s+de\s+(.+?)\)?\W*$", line, re.I)
        if m and individuals:
            flush_person()
            island = m.group(1).strip()
            continue
        surname_first = bool(profile.get("surname")) and chamber == "Senado" and re.match(r"^[A-ZÁÉÍÓÚÑ][\wáéíóúñ'’ -]+,\s+[A-ZÁÉÍÓÚÑ]", line)
        if is_person(line) or surname_first:
            flush_person(); flush_party()
            if individuals and chamber == "Senado":
                person_parts = [line]
                continue
            if cur is None:
                if not last_party:
                    continue
                cur = {"circunscripcion": PROVINCES[code][0], "camara": chamber, "orden": 0, "partido": last_party, "titulares": [], "suplentes": []}
                candidacies.append(cur)
            person_is_suplente = bool(SUPLENTE_PERSON.search(line))
            person_parts = [line]
            mode = "persons"
            continue
        if prose and PROSE_START.match(line):
            flush_person(); flush_party()
            cur = {"circunscripcion": PROVINCES[code][0], "camara": chamber, "orden": 0, "partido": "", "titulares": [], "suplentes": []}
            candidacies.append(cur)
            party_parts, mode, suplentes = [line], "prose", False
            if re.search(r"candidatos\s*:?$", line):
                mode = "idle"
            continue
        if mode == "prose":
            party_parts.append(line)
            if re.search(r"candidatos\s*:?$|:\s*$", line):
                mode = "idle"
            continue
        if prose and not is_person(line) and not person_parts:
            continue
        incomplete = bool(person_parts) and not re.search(r"[.)]\s*$", person_parts[-1])
        upper = is_upper(line) and sum(c.isalpha() for c in line) >= 4
        numbered = bool(re.match(r"^\W{0,4}(?:\d{1,2}|[Bb])\W{0,4}\s*\S", line)) and bool(PARTYISH.search(line))
        if incomplete and not (upper and len(line) > 25 and PARTYISH.search(line)):
            person_parts.append(line)
            continue
        if individuals and chamber == "Senado":
            if person_parts:
                person_parts.append(line)
            continue
        if upper or numbered:
            if mode == "party":
                party_parts.append(party_name(line) if not party_parts else line)
                continue
            flush_person(); flush_party()
            if profile.get("reset_chamber"):
                chamber = "Congreso"
            if profile.get("repeat_switch") and chamber == "Congreso" and len(candidacies) >= 4:
                key = re.sub(r"[^A-Z]", "", norm(party_name(line)))[:14]
                if any(re.sub(r"[^A-Z]", "", norm(c["partido"]))[:14] == key for c in candidacies[:3]):
                    chamber = "Senado"
            cur = {"circunscripcion": PROVINCES[code][0], "camara": chamber, "orden": 0, "partido": "", "titulares": [], "suplentes": []}
            candidacies.append(cur)
            party_parts = [party_name(line)]
            mode, suplentes = "party", False
            continue
        if mode == "party" and re.match(r"^[(\[]", line):
            party_parts.append(line)
    flush_person(); flush_party()
    groups = []  # (isla, clave, nombre del partido, personas)
    for (isl, party), names in ind.items():
        key = re.sub(r"[^a-z]", "", norm(party).lower())
        key = re.sub(r"(psoe|ucd|ap|udib|cja|fdi)$", "", key) or key
        for g in groups:
            if g[0] == isl and (g[1] == key or (min(len(key), len(g[1])) >= 18 and (g[1].startswith(key) or key.startswith(g[1])))):
                g[3].extend(names)
                break
        else:
            clean_party = party
            clean_party = re.sub(r"\)\s*\(", " (", clean_party)
            if clean_party.count("(") > clean_party.count(")"):
                clean_party += ")"
            elif clean_party.count("(") < clean_party.count(")"):
                clean_party = clean_party.replace(")", "", 1)
            groups.append([isl, key, clean_party.strip(" ."), list(names)])
    for isl, _, party, names in groups:
        people = [{"numero": i, "nombre": n, "suplentes": []} for i, n in enumerate(names, 1)]
        candidacies.append({"circunscripcion": isl or PROVINCES[code][0], "camara": "Senado", "orden": 0, "partido": party, "titulares": people, "suplentes": []})
    candidacies = [c for c in candidacies if c["titulares"]]
    if cert:
        merged = []
        for c in candidacies:
            twin = next((m for m in merged if m["camara"] == c["camara"] and m["partido"] == c["partido"]), None)
            if twin is None:
                merged.append(c)
            elif c["camara"] == "Senado":
                twin["titulares"] += c["titulares"]
            elif len(twin["titulares"]) >= (congress_seats("1977").get(code) or 99):
                twin["suplentes"] += c["titulares"]
            else:
                twin["titulares"] += c["titulares"]
        for m in merged:
            for lst in (m["titulares"], m["suplentes"]):
                for i, person in enumerate(lst, 1):
                    person["numero"] = i
        candidacies = merged
    want = congress_seats("1977").get(code)
    for c in candidacies:
        if c["camara"] == "Congreso" and want and len(c["titulares"]) > want and not c["suplentes"]:
            c["suplentes"] = c["titulares"][want:]
            c["titulares"] = c["titulares"][:want]
            for i, person in enumerate(c["suplentes"], 1):
                person["numero"] = i
    counts = {}
    for c in candidacies:
        counts[c["camara"]] = counts.get(c["camara"], 0) + 1
        c["orden"] = counts[c["camara"]]
        if not c["partido"]:
            c["partido"] = "Denominación ilegible en el BOE"
    return candidacies


def sections(pdf):
    out, cur = {}, None
    for line in read_lines([pdf]):
        m = re.search(r"Electoral de\W{0,3}(\S.*)$", line) if len(line) < 50 else None
        code = resolve_province(m.group(1).strip(" ’'.-")) if m else None
        if code:
            cur = code
            out.setdefault(code, [])
            continue
        if cur and re.match(r"^MINISTERIO|^Junta general", line):
            cur = None
        if cur:
            out[cur].append(line)
    # La última Junta (Zaragoza) va seguida de otros anuncios del BOE.
    if "50" in out:
        last = max((i for i, l in enumerate(out["50"]) if CLOSER.match(l)), default=len(out["50"]))
        out["50"] = out["50"][: last + 3]
    return out


def report(code, candidacies, seats):
    want = seats.get(code)
    print(f"== {code} {PROVINCES[code][0]} (escaños {want})")
    for c in candidacies:
        n = len(c["titulares"])
        flag = ""
        if c["camara"] == "Congreso" and want and not (1 <= n <= want + 3):
            flag = "  <<<"
        if c["camara"] == "Senado" and n > 4:
            flag = "  <<<"
        print(f"  {c['camara'][0]}{c['orden']:>2} {c['partido'][:48]:48} t={n} s={len(c['suplentes'])}{flag}")


def main():
    pdf = sys.argv[1]
    only = sys.argv[2:]
    seats = congress_seats("1977")
    secs = sections(pdf)
    result = {code: parse_province(code, lines) for code, lines in secs.items()}
    if only:
        for code in only:
            report(code, result.get(code, []), seats)
        return
    output = {"provincias": [{"codigo": c, "nombre": PROVINCES[c][0], "candidaturas": result.get(c, [])} for c in sorted(PROVINCES)]}
    out = ROOT / "public/1977/generales/datos-electorales/candidaturas.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(output, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    flagged = 0
    for code, cs in result.items():
        want = seats.get(code)
        for c in cs:
            n = len(c["titulares"])
            if (c["camara"] == "Congreso" and want and not (1 <= n <= want + 3)) or (c["camara"] == "Senado" and n > 4):
                flagged += 1
    print(f"1977: {sum(len(v) for v in result.values())} candidaturas, {flagged} con avisos; sin lista: {[PROVINCES[c][0] for c in PROVINCES if not result.get(c)]}")


if __name__ == "__main__":
    main()
