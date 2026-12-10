"""Aplica a mano, lista por lista, las correcciones del BOE de 1993 (BOE-A-1993-12794) que `apply_correcciones_1993.py` deja sin aplicar.

La corrección del BOE dice el número de la candidatura, la cámara y el nombre «donde dice» / «debe decir».
Aquí cada cambio lleva su provincia, su cámara y el número de la candidatura. El nombre «donde dice» solo sirve para
encontrar a la persona dentro de esa lista (parecido >= 0,75): así un OCR malo del BOE no mueve otro nombre.
Se puede repetir: lo que ya está corregido no cambia.

Uso: python scripts/apply_correcciones_1993_listas.py
"""
import difflib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_candidaturas_pdf import norm  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "public/1993/generales/datos-electorales/candidaturas.json"

# (provincia, cámara, n.º de candidatura, texto «donde dice», texto «debe decir»)
PERSONAS = [
    ("Albacete", "Senado", 5, "Victoria Valverdes Carame", "Victoria Valverde Carame"),
    ("Burgos", "Senado", 10, "Marcos Reollo Cuesta", "Marcos Reoyo Cuesta"),
    ("Ciudad Real", "Congreso", 10, "Juan Carlos Agenjo Fernández", "Juan Carlos Asenjo Fernández"),
    ("Córdoba", "Congreso", 6, "Misal", "Misas"),
    ("Córdoba", "Congreso", 8, "Isabel Fda.", "Isabel Fernanda"),
    ("Huesca", "Congreso", 1, "Ana Cristina Viñuelas Aso", "Ana Cristina Viñuales Aso"),
    ("Huesca", "Congreso", 4, "Angel María Muzas Rota", "Angel María Muzás Rota"),
    ("Huesca", "Congreso", 4, "José Luis Rubio Gracia", "José Luis Rubió Gracia"),
    ("Huesca", "Congreso", 7, "María Trinidad Aullo Aldunate", "María Trinidad Aulló Aldunate"),
    ("Huesca", "Senado", 5, "Rodolfo Ainsa Escartín", "Rodolfo Aínsa Escartín"),
    ("Lugo", "Congreso", 12, "Gonzalo Fernández Méndez", "Gonzalo Fernández López"),
    ("Lleida", "Congreso", 1, "Josep L. Olivé i Gasul", "Josep Lluís Olivé i Gassull"),
    ("Lleida", "Congreso", 1, "Ramón Giribert i Boneta", "Ramón Giribet i Boneta"),
    ("Lleida", "Congreso", 1, "Frances Xavier Sáez i Bellobí", "Francesc Xavier Sáez i Belloví"),
    ("Lleida", "Congreso", 3, "Josep M.a Turmo i Barrabés", "José M.a Turmo i Barrabés"),
    ("Lleida", "Congreso", 3, "Josep R. Farré i Rocaspana", "José Farré i Rocaspana"),
    ("Lleida", "Congreso", 4, "Ana Ariña Garrié", "Ana Ariño Garrié"),
    ("Lleida", "Congreso", 7, "M.a Pilar Martínez i Merlos", "M.a del Pilar Martínez i Merlos"),
    ("Lleida", "Congreso", 9, "Inmaculada Qui i Fontanals", "Immaculada Qui i Fontanals"),
    ("Lleida", "Congreso", 9, "Carles Benet i Pelegrí", "Carlos Benet i Pelegrí"),
    ("Lleida", "Congreso", 12, "Montserrat Santper Altisent", "Montserrat Samper Altisent"),
    ("Lleida", "Congreso", 13, "Elena Tifón Masoll", "Elena Tiffón Masoll"),
    ("Lleida", "Congreso", 14, "Joan Franquet i Bosch", "Juan Franquet i Bosch"),
    ("Lleida", "Congreso", 16, "Josep Angel Comes Serret", "José Angel Comes Serret"),
    ("Lleida", "Senado", 4, "Miguel Aguilá i Barril", "Miquel Aguilá i Barril"),
    ("Lleida", "Senado", 4, "Antoni Roig i Pérez", "Antonio Roig i Pérez"),
    ("Madrid", "Congreso", 14, "Tomás Márquez Fernández Bernal", "Tomás Marqués Fernández Bernal"),
    ("Madrid", "Congreso", 14, "Felipe Cano Sancho", "Felipe Cano Sánchez"),
    ("Madrid", "Congreso", 19, "Fernando Gallo Fernández", "Fernando Gayo Fernández"),
    ("Madrid", "Congreso", 22, "María Soledad Monte López", "María Soledad Montes López"),
    ("Madrid", "Congreso", 22, "Juan Villanova Guardiola", "Juan Vilanova Guardiola"),
    ("Madrid", "Congreso", 22, "María Cristian Folch Baiges", "María Cristina Folch Baiges"),
    ("Madrid", "Congreso", 23, "Pedro Antonio Fournier Fernández", "Pedro Antonio Fournier Ferrández"),
    ("Madrid", "Senado", 17, "Justo Cancerrada Bravo", "Justo Calcerrada Bravo"),
    ("Madrid", "Senado", 22, "Teodoro Blasco López", "Teodora Blasco López"),
    ("Madrid", "Senado", 30, "José Márquez Ullate", "José Marqués Ullate"),
    ("Murcia", "Congreso", 3, "José Joaquín Peñarrubia Aguius", "José Joaquín Peñarrubia Agius"),
    ("Murcia", "Congreso", 4, "Susana Rodríguez Martínez", "Susano Rodríguez Martínez"),
    ("Murcia", "Congreso", 6, "Manuel Vilodres Campillos", "Manuel Villodres Campillos"),
    ("Navarra", "Senado", 1, "J. Antonio Urbiola Machinandiarena", "José Antonio Urbiola Machinandiarena"),
    ("Navarra", "Senado", 10, "Pilar Aramburu González", "Pilar Aramburo González"),
        ("Ceuta", "Congreso", "OBRERO", "María del Carmen Cedeira Morterero", "María del Carmen Cerdeira Morterero"),
    ("Ceuta", "Senado", "CENTRO DEMOCRATICO", "Pedro José Melguizo Cervantes", "Pedro Jesús Melguizo Cervantes"),
    ("Ceuta", "Senado", "INICIATIVA", "Mohamed Mahamed Abdeselam", "Mohamed Mohamed Abdeselam"),
]

# (provincia, cámara, n.º de candidatura, texto que debe llevar la denominación antes, denominación nueva)
PARTIDOS = [
    ("Badajoz", "Congreso", 7, "NUEVO PARTIDO SOCIALISTA", "COALICION POR UN NUEVO PARTIDO SOCIALISTA (NPS)"),
    ("Badajoz", "Senado", 7, "NUEVO PARTIDO SOCIALISTA", "COALICION POR UN NUEVO PARTIDO SOCIALISTA (NPS)"),
    ("Burgos", "Congreso", 9, "CIUDADANA", 'AGRUPACION CIUDADANA INDEPENDIENTE "A.C.I.-PANTERAS GRISES DE ESPAÑA" (ACI)'),
    ("Burgos", "Congreso", 11, "FALANGE", "FALANGE ESPAÑOLA DE LAS J.O.N.S. (FE-JONS)"),
    ("Burgos", "Congreso", 15, "NUEVO PARTIDO SOCIALISTA", "COALICION POR UN NUEVO PARTIDO SOCIALISTA (NPS)"),
    ("Burgos", "Senado", 2, "FALANGE", "FALANGE ESPAÑOLA DE LAS J.O.N.S. (FE-JONS)"),
    ("Burgos", "Senado", 3, "CIUDADANA", 'AGRUPACION CIUDADANA INDEPENDIENTE "A.C.I.-PANTERAS GRISES DE ESPAÑA" (ACI)'),
    ("Córdoba", "Congreso", 16, "MATEOS", "AGRUPACION RUIZ MATEOS-ALIANZA DEMOCRATICA EUROPEA (RUIZ MATEOS)"),
    ("Córdoba", "Senado", 8, "MATEOS", "AGRUPACION RUIZ MATEOS-ALIANZA DEMOCRATICA EUROPEA (RUIZ MATEOS)"),
    ("Córdoba", "Senado", 12, "ANDALUCIA", "PARTIDO SOCIALISTA OBRERO ESPAÑOL DE ANDALUCIA (PSOE DE ANDALUCIA)"),
    ("Gipuzkoa", "Congreso", 8, "EUSKADI", "PARTIDO SOCIALISTA DE EUSKADI-EUSKADIKO EZKERRA [PSE-EE (PSOE)]"),
    ("Gipuzkoa", "Senado", 1, "EUSKADI", "PARTIDO SOCIALISTA DE EUSKADI-EUSKADIKO EZKERRA [PSE-EE (PSOE)]"),
    ("Huesca", "Congreso", 8, "NUEVO PARTIDO SOCIALISTA", "COALICION POR UN NUEVO PARTIDO SOCIALISTA (CNPS)"),
    ("Huesca", "Senado", 8, "NUEVO PARTIDO SOCIALISTA", "COALICION POR UN NUEVO PARTIDO SOCIALISTA (CNPS)"),
    ("Navarra", "Congreso", 8, "NUEVO PARTIDO SOCIALISTA", "COALICION POR UN NUEVO PARTIDO SOCIALISTA (NPS)"),
    ("Navarra", "Senado", 4, "NUEVO PARTIDO SOCIALISTA", "COALICION POR UN NUEVO PARTIDO SOCIALISTA (NPS)"),
    ("Palencia", "Congreso", 15, "RUIZ MATE", "AGRUPACION RUIZ MATEOS (ARM)"),
    ("Palencia", "Senado", 1, "RUIZ MATE", "AGRUPACION RUIZ MATEOS (ARM)"),
]


def base(name):
    name = re.sub(r"\s*[\(\[].*$", "", name)
    return norm(name)


def similar(a, b):
    return difflib.SequenceMatcher(None, base(a), base(b)).ratio()


def people_of(candidacy):
    for person in candidacy["titulares"] + candidacy["suplentes"]:
        yield person
        for sub in person.get("suplentes", []):
            yield sub


def main():
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    provinces = {p["nombre"]: p for p in data["provincias"]}

    def find(province, chamber, order):
        if isinstance(order, str):
            return next((c for c in provinces[province]["candidaturas"] if c["camara"] == chamber and order in norm(c["partido"])), None)
        return next((c for c in provinces[province]["candidaturas"] if c["camara"] == chamber and c["orden"] == order), None)

    done = already = missing = 0
    for province, chamber, order, old, new in PERSONAS:
        candidacy = find(province, chamber, order)
        if candidacy is None:
            print(f"  SIN LISTA {province} {chamber} {order}: {old}")
            missing += 1
            continue
        if any(base(p["nombre"]) == base(new) for p in people_of(candidacy)):
            already += 1
            continue
        # Nombres pegados por el OCR: se busca el nombre dentro de una ventana de palabras.
        window = None
        for person in people_of(candidacy):
            words = person["nombre"].split()
            size = len(old.split())
            for start in range(0, max(1, len(words) - size + 1)):
                chunk = " ".join(words[start : start + size])
                if len(words) > size and similar(chunk, old) >= 0.85:
                    window = (person, start, size)
        if window:
            person, start, size = window
            words = person["nombre"].split()
            person["nombre"] = " ".join(words[:start] + [new] + words[start + size :])
            done += 1
            continue
        ranked = sorted(people_of(candidacy), key=lambda p: -similar(p["nombre"], old))
        best = ranked[0] if ranked else None
        if best is not None and old.endswith(".") and old[:-1] in best["nombre"]:
            best["nombre"] = best["nombre"].replace(old, new, 1)
            done += 1
            continue
        # Un apellido suelto («Misal») se busca dentro del nombre; el resto, por parecido de todo el nombre.
        if best is None or similar(best["nombre"], old) < 0.75:
            if " " not in old:
                best = next((p for p in people_of(candidacy) if re.search(r"\b" + re.escape(old[:3]), p["nombre"])), None)
                if best:
                    best["nombre"] = re.sub(r"\b" + re.escape(old[:3]) + r"\S*", new, best["nombre"], count=1)
                    done += 1
                    continue
            print(f"  NO ENCAJA {province} {chamber} {order}: «{old}» (mejor: {best['nombre'] if best else None})")
            missing += 1
            continue
        suffix = re.search(r"\s*[\(\[].*$", best["nombre"])
        best["nombre"] = new + (suffix.group(0) if suffix and "(" not in new else "")
        done += 1

    for province, chamber, order, hint, new in PARTIDOS:
        candidacy = find(province, chamber, order)
        if candidacy is None:
            print(f"  SIN LISTA {province} {chamber} {order}: {hint}")
            missing += 1
            continue
        if norm(candidacy["partido"]) == norm(new):
            already += 1
        elif norm(hint) in norm(candidacy["partido"]) or candidacy["partido"] == "Denominación ilegible en el BOE":
            candidacy["partido"] = new
            done += 1
        else:
            print(f"  NO ENCAJA {province} {chamber} {order}: «{candidacy['partido']}»")
            missing += 1

    # Lugo: «la candidatura 16 (Unificación Comunista de España) es la 15, y la 17 (Agrupación Ruiz Mateos) es la 16».
    lugo = [c for c in provinces["Lugo"]["candidaturas"] if c["camara"] == "Congreso"]
    by_order = {c["orden"]: c for c in lugo}
    if 17 in by_order and "RUIZ" in norm(by_order[17]["partido"]) and 16 in by_order and "UNIFICACION" in norm(by_order[16]["partido"]):
        by_order[16]["orden"], by_order[17]["orden"] = 15, 16
        done += 2

    JSON_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"1993 (por listas): {done} cambios aplicados, {already} ya estaban, {missing} sin aplicar")


if __name__ == "__main__":
    main()
