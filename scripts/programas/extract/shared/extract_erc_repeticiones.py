"""Extract ERC programs for the 10N 2019 and 26J 2016 general elections.

Usage:
  python scripts/extract_erc_repeticiones.py <pdf> <json> [--depurar <archivo>]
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


def category(text: str) -> str:
    best = None
    best_count = 0
    for category_id, patterns in CATEGORY_PATTERNS.items():
        count = sum(len(re.findall(pattern, text, re.IGNORECASE)) for pattern in patterns)
        if count > best_count:
            best = category_id
            best_count = count
    return best or "democracia"


def matches(text: str, patterns: dict[str, str]) -> list[str]:
    return [name for name, pattern in patterns.items() if re.search(pattern, text, re.IGNORECASE)]


def add_measure(measures: list[dict], text: str, page: int, block_id: int, section_id: str) -> None:
    clean = clean_text(text)
    if not clean or len(clean) < 8:
        return
    title = make_sentence_case(make_short_title(clean)).rstrip(" .;:")
    if not title:
        title = make_sentence_case(clean[:100])
    measures.append({
        "n": len(measures) + 1,
        "bloque": block_id,
        "seccion": section_id,
        "pagina": page,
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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf")
    parser.add_argument("out")
    parser.add_argument("--depurar")
    args = parser.parse_args()

    pdf = Path(args.pdf).resolve()
    out = Path(args.out).resolve()
    is_2019 = "2019" in str(out)
    doc = fitz.open(pdf)

    election = "Elecciones generales · 10 de noviembre de 2019" if is_2019 else "Elecciones generales · 26 de junio de 2016"
    date = "2019-10-30" if is_2019 else "2016-06-09"
    program_name = "Programa electoral 2019" if is_2019 else "Programa electoral 2016"
    source = (
        "https://static.esquerra.cat/arxius/programes/e2019-2_programa.pdf"
        if is_2019
        else "https://static.esquerra.cat/uploads/20171218/e2016_programa.pdf"
    )
    local_pdf = (
        "/repeticiones/2019/generales/programas/erc-programa-elecciones-generales-10n-2019.pdf"
        if is_2019
        else "/repeticiones/2016/generales/programas/erc-programa-elecciones-generales-26j-2016.pdf"
    )

    blocks: list[dict] = []
    sections: list[dict] = []
    measures: list[dict] = []
    block_id = 3
    section_id = "3.1"
    section_counts: dict[int, int] = {}

    def ensure_block(title: str) -> int:
        nonlocal block_id
        existing = next((item for item in blocks if item["titulo"] == title), None)
        if existing:
            block_id = existing["id"]
            return block_id
        block_id = len(blocks) + 1
        blocks.append({
            "id": block_id,
            "titulo": title,
            "lema": "",
            "cita": "",
            "intro": "",
            "pagina": 1,
        })
        return block_id

    def ensure_section(title: str, page: int) -> str:
        nonlocal section_id
        title = re.sub(r"^\d+(?:\.\d+)*\.?\s*", "", title).strip(" .")
        existing = next((item for item in sections if item["titulo"] == title), None)
        if existing:
            section_id = existing["id"]
            return section_id
        section_counts[block_id] = section_counts.get(block_id, 0) + 1
        section_id = f"{block_id}.{section_counts[block_id]}"
        sections.append({
            "id": section_id,
            "bloque": block_id,
            "titulo": title,
            "tituloFrase": title,
            "intro": "",
            "pagina": page,
            "subapartados": [],
        })
        return section_id

    for page_no, page in enumerate(doc, 1):
        lines = page.get_text().splitlines()
        if is_2019:
            if page_no <= 7:
                ensure_block("Compromís amb la llibertat")
                ensure_section("COMPROMÍS AMB LA LLIBERTAT", page_no)
            elif page_no <= 13:
                ensure_block("Tornarem més forts")
                ensure_section("TORNAREM MÉS FORTS", page_no)
            else:
                ensure_block("Enfortim-nos per guanyar la República")

        for line in lines:
            stripped = line.strip()
            if "..." in stripped or "…" in stripped:
                continue
            roman = re.fullmatch(r"([IVX]+)\.\s+(.+)", stripped)
            if roman:
                title_map = {
                    "I": "Compromís amb la llibertat",
                    "II": "Tornarem més forts" if is_2019 else "La implementació del mandat democràtic del 27S",
                    "III": "Enfortim-nos per guanyar la República" if is_2019 else "La República catalana al servei de les persones",
                }
                ensure_block(title_map.get(roman.group(1), roman.group(2)))
                ensure_section(roman.group(2), page_no)
                continue

            if is_2019:
                numbered = re.match(r"^(\d+(?:\.\d+)*)\.?\s+(.+)$", stripped)
                if numbered and len(stripped) < 180:
                    ensure_section(numbered.group(2), page_no)
            else:
                numbered = re.match(r"^(\d+(?:\.\d+)*)\.?\s+(.+)$", stripped)
                if numbered and len(stripped) < 180:
                    if stripped.startswith("1."):
                        ensure_block("La implementació del mandat democràtic del 27S")
                    elif stripped.startswith("2."):
                        ensure_block("La República catalana al servei de les persones")
                    elif stripped.startswith("3."):
                        ensure_block("La República catalana al servei dels interessos comuns")
                    ensure_section(numbered.group(2), page_no)

        if is_2019:
            if page_no <= 13:
                for index, text_line in enumerate(lines):
                    if not re.fullmatch(r"\d+\.", text_line.strip()):
                        continue
                    parts = []
                    for following in lines[index + 1:index + 30]:
                        stripped = following.strip()
                        if re.fullmatch(r"\d+\.", stripped):
                            break
                        if not stripped or re.fullmatch(r"\d{1,3}", stripped):
                            continue
                        if stripped == "programa eleccions generals 2019":
                            continue
                        parts.append(stripped)
                    add_measure(measures, " ".join(parts), page_no, block_id, section_id)
            marker = "•"
            for index, text_line in enumerate(lines):
                if text_line.strip() != marker:
                    continue
                parts = []
                for following in lines[index + 1:index + 30]:
                    stripped = following.strip()
                    if stripped == marker:
                        break
                    if not stripped or stripped == "programa eleccions generals 2019" or re.fullmatch(r"\d{1,3}", stripped):
                        continue
                    parts.append(stripped)
                add_measure(measures, " ".join(parts), page_no, block_id, section_id)
        else:
            marker = "—"
            for index, text_line in enumerate(lines):
                if text_line.strip() != marker:
                    continue
                parts = []
                for following in lines[index + 1:index + 20]:
                    stripped = following.strip()
                    if stripped == marker:
                        break
                    if not stripped or re.fullmatch(r"\d{1,3}", stripped):
                        continue
                    parts.append(stripped)
                add_measure(measures, " ".join(parts), page_no, block_id, section_id)

            if 3 <= page_no <= 4:
                for index, text_line in enumerate(lines):
                    if text_line.strip() != "#noupaís":
                        continue
                    parts = []
                    for following in lines[index + 1:index + 8]:
                        stripped = following.strip()
                        if stripped == "#noupaís" or re.fullmatch(r"\d{1,3}", stripped):
                            break
                        if stripped:
                            parts.append(stripped)
                    ensure_block("La República catalana al servei de les persones")
                    ensure_section("El programa en 10 punts", page_no)
                    add_measure(measures, " ".join(parts), page_no, block_id, section_id)

    if not blocks:
        ensure_block("Programa electoral")
    if not sections:
        ensure_section("Propostes", 1)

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

    cifras_specs = (
        [
            ("0,7%", "d'ajuda oficial", "assolir el 0,7% d'ajuda oficial de cooperació al desenvolupament", "0,7% d’ajuda oficial"),
            ("40%", "despesa militar", "reduir en un 40% la despesa militar espanyola en tres anys", "Reduir en un 40% la despesa militar"),
            ("16 anys", "edat de vot", "impulsar el dret a vot a partir dels 16 anys", "a partir dels 16 anys"),
            ("50%", "llei de dependència", "compliment de la llei de dependència amb el 50% de finançament mínim", "50% de finançament"),
            ("0,3%", "del PIB", "elevar l'objectiu de dèficit autonòmic a un mínim del 0,3% del PIB", "mínim del 0,3% del PIB"),
            ("3,5%", "del PIB", "assolir un finançament del sistema de recerca del 3,5% del PIB", "3,5% del PIB"),
            ("40%", "subvencions R+D", "incrementar un 40% el pressupost de subvencions per a recerca civil", "incrementant un 40%"),
            ("100%", "del territori", "desenvolupar xarxes de fibra òptica fins a la llar al 100% del territori", "100% del territori"),
            ("1.200 euros", "salari mínim", "incrementar el salari mínim interprofessional fins a un mínim de 1.200 euros mensuals", "1.200 euros mensuals"),
            ("15%", "habitatge protegit", "que el 15% dels habitatges de primera residència siguin assequibles en vint anys", "15% dels habitatges"),
            ("1%", "cultural", "transferència de la titularitat i gestió de l'1% cultural", "1% cultural"),
            ("4%", "IVA cultural", "aplicació de l'IVA reduït del 4% a tots els productes culturals", "IVA reduït del 4%"),
        ]
        if is_2019
        else [
            ("16 anys", "edat de vot", "dret de vot al jovent de més de 16 anys", "més de 16 anys"),
            ("1.000 euros", "SMI", "increment de l'SMI a 1.000 euros", "1.000 euros"),
        ]
    )
    plazos_specs = (
        [
            ("Immediat", "Negociar el traspàs immediat de la competència plena de trànsit i seguretat viària", "traspàs immediat de la competència plena de trànsit"),
            ("En 3 anys", "Reduir en un 40% la despesa militar espanyola en tres anys", "despesa militar espanyola en tres anys"),
            ("2030", "Articulació d'una estratègia marítima per a Catalunya amb horitzó 2030", "per al 2030"),
            ("En 20 anys", "Mandat de solidaritat urbana per assolir el 15% d'habitatge protegit en vint anys", "en un termini de vint anys"),
        ]
        if is_2019
        else []
    )
    deroga_specs = (
        [
            ("Llei mordassa", "Derogació de la llei mordassa"),
            ("Cadena perpètua (presó permanent revisable)", "Derogació de la cadena perpètua"),
            ("Reformes laborals del PP i del PSOE", "Derogar les reformes laborals"),
            ("Article 315.3 del Codi Penal", "315.3 de la Llei Orgànica del Codi Penal"),
            ("Reial decret 900/2015 d'autoconsum elèctric", "derogació del Reial decret 900/2015"),
            ("Llei d'estrangeria", "Derogar la llei d’estrangeria"),
        ]
        if is_2019
        else [
            ("Llei Mordassa", "Derogació de la ‘Llei Mordassa’"),
            ("Cadena perpètua", "Derogació de la cadena perpètua"),
            ("Legislació contra el medi ambient", "Derogació de legislació contra el medi ambient"),
        ]
    )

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

    out.parent.mkdir(parents=True, exist_ok=True)
    program = {
        "id": "erc",
        "partido": "Esquerra Republicana de Catalunya",
        "siglas": "ERC",
        "color": "#ffa51f",
        "colorClaro": "#ffe8c7",
        "comunidad": "Cataluña",
        "programa": program_name,
        "subtitulo": f"Programa electoral per a les eleccions generals del {'10 de novembre de 2019' if is_2019 else '26 de juny de 2016'}",
        "elecciones": election,
        "vacio": False,
        "pdf": local_pdf,
        "fuentePdf": source,
        "paginas": len(doc),
        "fechaPdf": date,
        "unidadMedida": "propuesta",
        "unidadMedidas": "propuestas",
        "observaciones": [
            f"Programa oficial d’Esquerra Republicana per a les eleccions generals del {'10 de novembre de 2019' if is_2019 else '26 de juny de 2016'}, extret del PDF de transparència del partit.",
            "Les mesures són les llistes i viñetes del PDF; els textos argumentatius no compten com a compromisos.",
            "Les categories són una classificació automàtica per paraules i poden contenir errors.",
        ],
        "presentacion": {
            "titulo": "Presentació",
            "texto": "El programa oficial d’Esquerra Republicana per a aquesta convocatòria, preservat des del portal de transparència del partit.",
        },
        "cifras": cifras_out,
        "plazos": plazos_out,
        "ordenPlazos": orden_plazos,
        "verbos": [],
        "bloques": blocks,
        "secciones": sections,
        "medidas": measures,
    }
    out.write_text(json.dumps(program, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(measures)} mesures en {len(blocks)} blocs i {len(sections)} seccions: {out}")

    if args.depurar:
        lines = [
            f"{m['n']}. {m['bloque']} > {m['seccion']} | p. {m['pagina']}\n{m['titulo']}\n{m['texto']}\n"
            for m in measures
        ]
        Path(args.depurar).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
