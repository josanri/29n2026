"""Extract Esquerra Republicana's official 28 April 2019 general-election program.

Layout:
- Roman block headings in 18 pt bold.
- Section headings in 16 pt bold.
- Subsection headings in 12 pt bold.
- Measures are bullets in OpenSymbol/Symbol.

Usage:
  python scripts/extract_erc_2019.py [--depurar <archivo>]
"""

from __future__ import annotations

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import argparse
import json
import re
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_2023_common import (
    CATEGORY_PATTERNS,
    EXTRA_COLECTIVOS,
    EXTRA_PALANCAS,
    EXTRA_TERRITORIOS,
    clean_text,
    make_sentence_case,
    make_short_title,
)

ROOT = Path(__file__).resolve().parents[5]
PDF = ROOT / "public" / "2019" / "generales" / "programas" / "erc-programa-elecciones-generales-28a-2019.pdf"
OUT = ROOT / "src" / "data" / "2019" / "generales" / "programas" / "erc.json"

SOURCE = (
    "https://static.esquerra.cat/arxius/programes/e2019-programa.pdf"
)

BLOCKS = {
    "I": "Compromís amb la llibertat",
    "II": "Va de llibertat",
    "III": "República és llibertat",
    "IV": "Desigualtat o cohesió social",
    "V": "Precarietat o prosperitat",
    "VI": "Especulació o sostenibilitat",
    "VII": "Uniformitat o diversitat",
}


def line_text(line: dict) -> tuple[str, float, str, bool]:
    spans = [span for span in line["spans"] if span["text"].strip()]
    if not spans:
        return "", 0, "", False
    parts = []
    bullet = False
    for span in sorted(spans, key=lambda item: item["bbox"][0]):
        text = span["text"].strip()
        if span["font"] in {"OpenSymbol", "Symbol"} or "•" in text:
            bullet = True
            text = text.replace("•", "").strip()
        if text:
            parts.append(text)
    text = " ".join(parts)
    text = re.sub(r"\s+", " ", text).strip()
    size = max(span["size"] for span in spans)
    font = " ".join(span["font"] for span in spans)
    return text, size, font, bullet


def category(text: str) -> str:
    best = None
    best_count = 0
    for category_id, patterns in CATEGORY_PATTERNS.items():
        count = sum(len(re.findall(pattern, text, re.IGNORECASE)) for pattern in patterns)
        if count > best_count:
            best = category_id
            best_count = count
    if best:
        return best
    return "democracia"


def matches(text: str, patterns: dict[str, str]) -> list[str]:
    return [name for name, pattern in patterns.items() if re.search(pattern, text, re.IGNORECASE)]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--depurar", metavar="ARCHIVO")
    args = parser.parser_args() if False else parser.parse_args()

    doc = fitz.open(PDF)
    blocks = []
    sections = []
    measures = []
    block = "República és llibertat"
    block_id = 3
    section = "Introducció"
    section_id = "3.1"
    section_counts = {}

    def ensure_block(title: str) -> str:
        nonlocal block, block_id
        block = title
        block_id = next((item["id"] for item in blocks if item["titulo"] == title), len(blocks) + 1)
        if title not in [item["titulo"] for item in blocks]:
            blocks.append({
                "id": block_id,
                "titulo": title,
                "lema": "",
                "cita": "",
                "intro": "",
                "pagina": 1,
            })
        return title

    def ensure_section(title: str) -> str:
        nonlocal section, section_id
        title = re.sub(r"^\d+(?:\.\d+)*\.\s*", "", title).strip()
        title = title.strip(" .")
        section = title or "Introducció"
        existing = next((item for item in sections if item["titulo"] == section), None)
        if existing:
            section_id = existing["id"]
        else:
            section_counts[block_id] = section_counts.get(block_id, 0) + 1
            section_id = f"{block_id}.{section_counts[block_id]}"
            sections.append({
                "id": section_id,
                "bloque": block_id,
                "titulo": section,
                "tituloFrase": section,
                "intro": "",
                "pagina": 1,
                "subapartados": [],
            })
        return section

    for page_no, page in enumerate(doc, 1):
        if page_no < 6:
            continue
        rows = []
        for block_data in page.get_text("dict").get("blocks", []):
            for line in block_data.get("lines", []):
                text, size, font, bullet = line_text(line)
                if text:
                    y = line["bbox"][1]
                    rows.append((y, text, size, font, bullet))
        rows.sort(key=lambda row: row[0])

        for _, text, size, font, bullet in rows:
            roman = re.fullmatch(r"([IVX]+)\.\s+(.+)", text, re.IGNORECASE)
            numbered = re.fullmatch(r"(\d+)\.\s+(.+)", text)
            subsection = re.fullmatch(r"([AB])\)\s+(.+)", text, re.IGNORECASE)

            if roman and size >= 14 and "Bold" in font:
                ensure_block(BLOCKS.get(roman.group(1).upper(), roman.group(2)))
                ensure_section(roman.group(2))
                continue
            if subsection and size >= 10 and "Bold" in font:
                ensure_section(subsection.group(2))
                continue
            if numbered and size >= 14 and "Bold" in font:
                ensure_section(numbered.group(2))
                continue

        lines = page.get_text().splitlines()
        for index, text_line in enumerate(lines):
            if text_line.strip() != "•":
                continue
            parts = []
            for following in lines[index + 1:index + 30]:
                stripped = following.strip()
                if stripped == "•":
                    break
                if not stripped:
                    continue
                if stripped == "Programa eleccions generals 2019":
                    continue
                if re.fullmatch(r"\d{1,3}", stripped):
                    break
                parts.append(stripped)
            clean = clean_text(" ".join(parts))
            if not clean or len(clean) < 8:
                continue
            title = make_sentence_case(make_short_title(clean)).rstrip(" .;:")
            if not title:
                title = make_sentence_case(clean[:100])
            measures.append({
                "n": len(measures) + 1,
                "bloque": block_id,
                "seccion": section_id,
                "pagina": page_no,
                "subapartado": None,
                "titulo": title,
                "tituloFrase": make_sentence_case(make_short_title(clean)),
                "texto": clean,
                "oculta": False,
                "categoria": category(clean),
                "colectivos": matches(clean, EXTRA_COLECTIVOS),
                "palancas": matches(clean, EXTRA_PALANCAS),
                "territorios": matches(clean, EXTRA_TERRITORIOS),
                "cifras": [],
                "plazo": None,
                "deroga": None,
            })

    used_sections = {m["seccion"] for m in measures}
    used_blocks = {m["bloque"] for m in measures}
    block_map: dict[int, int] = {}
    clean_blocks: list[dict] = []
    for b in blocks:
        if b["id"] not in used_blocks:
            continue
        new_id = len(clean_blocks) + 1
        block_map[b["id"]] = new_id
        clean_blocks.append({**b, "id": new_id})
    section_map: dict[str, str] = {}
    clean_section_counts: dict[int, int] = {}
    clean_sections: list[dict] = []
    for s in sections:
        if s["id"] not in used_sections or s["bloque"] not in block_map:
            continue
        nb = block_map[s["bloque"]]
        clean_section_counts[nb] = clean_section_counts.get(nb, 0) + 1
        new_sid = f"{nb}.{clean_section_counts[nb]}"
        section_map[s["id"]] = new_sid
        clean_sections.append({**s, "id": new_sid, "bloque": nb})
    for m in measures:
        m["bloque"] = block_map[m["bloque"]]
        m["seccion"] = section_map[m["seccion"]]
    blocks, sections = clean_blocks, clean_sections

    cifras_specs = [
        ("0,7%", "d'ajuda oficial", "assolir el 0,7% d'ajuda oficial de cooperació al desenvolupament", "0,7% d’ajuda oficial"),
        ("40%", "despesa militar", "reduir en un 40% la despesa militar espanyola en tres anys", "Reduir en un 40% la despesa militar"),
        ("16 anys", "edat de vot", "impulsar el dret a vot a partir dels 16 anys", "a partir dels 16 anys"),
        ("50%", "llei de dependència", "compliment de la llei de dependència amb el 50% de finançament", "50% de finançament"),
        ("0,3%", "del PIB", "elevar l'objectiu de dèficit autonòmic a un mínim del 0,3% del PIB", "mínim del 0,3% del PIB"),
        ("3,5%", "del PIB", "assolir un finançament del sistema de recerca del 3,5% del PIB", "3,5% del PIB"),
        ("40%", "subvencions R+D", "incrementar un 40% el pressupost de subvencions per a recerca civil", "incrementant un 40%"),
        ("100%", "del territori", "desenvolupar xarxes de fibra òptica fins a la llar al 100% del territori", "100% del territori"),
        ("1.200 euros", "salari mínim", "establir un salari mínim al voltant dels 1.200 euros", "1.200 euros"),
        ("15%", "habitatge protegit", "que el 15% dels habitatges de primera residència siguin assequibles en vint anys", "15% dels habitatges"),
        ("1%", "cultural", "transferència de la titularitat i gestió de l'1% cultural", "1% cultural"),
        ("4%", "IVA cultural", "aplicació de l'IVA reduït del 4% a tots els productes culturals", "IVA reduït del 4%"),
    ]
    plazos_specs = [
        ("Immediat", "Negociar el traspàs immediat de la competència plena de trànsit i seguretat viària", "traspàs immediat de la competència plena de trànsit"),
        ("En 3 anys", "Reduir en un 40% la despesa militar espanyola en tres anys", "despesa militar espanyola en tres anys"),
        ("2030", "Articulació d'una estratègia marítima per a Catalunya amb horitzó 2030", "per al 2030"),
        ("En 20 anys", "Mandat de solidaritat urbana per assolir el 15% d'habitatge protegit en vint anys", "en un termini de vint anys"),
    ]
    deroga_specs = [
        ("Llei d'amnistia de 1977 i Llei orgànica 1/2014 de justícia universal", "Derogació de la llei d’amnistia"),
        ("Llei mordassa", "Derogació de la llei mordassa"),
        ("Cadena perpètua (presó permanent revisable)", "Derogació de la cadena perpètua"),
        ("Reformes laborals del PP i del PSOE", "Derogar les reformes laborals"),
        ("Article 315.3 del Codi Penal", "315.3 de la Llei Orgànica del Codi Penal"),
        ("Reial decret 900/2015 d'autoconsum elèctric", "derogació del Reial decret 900/2015"),
        ("Llei d'estrangeria", "Derogar la llei d’estrangeria"),
    ]

    cifras_out = []
    for valor, unidad, texto, needle in cifras_specs:
        for m in measures:
            if needle.lower() in m["texto"].lower():
                if needle not in m["cifras"]:
                    m["cifras"].append(needle)
                cifras_out.append({"valor": valor, "unidad": unidad, "texto": texto, "contexto": needle, "medida": m["n"]})
                break

    plazos_out = []
    for plazo, texto, needle in plazos_specs:
        for m in measures:
            if needle.lower() in m["texto"].lower():
                if not m["plazo"]:
                    m["plazo"] = plazo
                plazos_out.append({"plazo": plazo, "texto": texto, "medida": m["n"]})
                break

    for label, needle in deroga_specs:
        for m in measures:
            if needle.lower() in m["texto"].lower():
                m["deroga"] = label
                break

    orden_plazos = [p for p in ["Immediat", "En 3 anys", "2030", "En 20 anys"] if any(x["plazo"] == p for x in plazos_out)]

    program = {
        "id": "erc",
        "partido": "Esquerra Republicana de Catalunya",
        "siglas": "ERC",
        "color": "#ffb000",
        "colorClaro": "#ffe5a3",
        "comunidad": "Cataluña",
        "vacio": False,
        "programa": "Programa electoral 2019",
        "subtitulo": "Programa electoral per a les eleccions generals del 28 d'abril de 2019",
        "elecciones": "Elecciones generales · 28 de abril de 2019",
        "pdf": "/2019/generales/programas/erc-programa-elecciones-generales-28a-2019.pdf",
        "fuentePdf": SOURCE,
        "paginas": len(doc),
        "fechaPdf": "2019-05-03",
        "unidadMedida": "propuesta",
        "unidadMedidas": "propuestas",
        "observaciones": [
            "Programa oficial d'Esquerra Republicana per a les eleccions generals del 28 d'abril de 2019.",
            "Les mesures són les llistes amb viñetes del PDF; els textos del cos argumentatiu no s'han comptat com a compromisos.",
            "Les categories són una classificació automàtica per paraules i poden contenir errors.",
        ],
        "presentacion": {
            "titulo": "Presentació",
            "texto": "Us presentem el programa electoral d’Esquerra Republicana amb vista a les eleccions al Congrés i al Senat del 28 d’abril.",
        },
        "cifras": cifras_out,
        "plazos": plazos_out,
        "ordenPlazos": orden_plazos,
        "verbos": [],
        "bloques": blocks,
        "secciones": sections,
        "medidas": measures,
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(program, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(measures)} mesures en {len(blocks)} blocs i {len(sections)} seccions: {OUT.relative_to(ROOT)}")

    if args.depurar:
        lines = []
        for measure in measures:
            lines.append(
                f"{measure['n']}. {measure['bloque']} > {measure['seccion']} | p. {measure['pagina']}\n"
                f"{measure['titulo']}\n{measure['texto']}\n"
            )
        Path(args.depurar).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
