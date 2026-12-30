"""Extrae los programas de EAJ-PNV para las generales del 28 de abril y del 10 de noviembre de 2019.

Los dos PDF son oficiales (eaj-pnv.eus) y tienen la misma maqueta (AvenirNext y BrandonGrotesque, dos columnas):
- 14 capítulos («›» de 30 pt y título BrandonGrotesque 13 pt). El primero es el análisis de la legislatura,
  que va como presentación. Los otros 13 son los bloques.
- Cada propuesta empieza con «›» (BrandonGrotesque-Medium 21 pt); su texto va sangrado 14 pt y su entradilla
  en AvenirNext-DemiBold es el título.
- En el capítulo 2 los compromisos no llevan «›»: son párrafos enteros en DemiBold, al margen de la columna.
- La prosa del capítulo va al margen de la columna. «10 razones para votar a EAJ-PNV» (al final) es un resumen.

Uso: python scripts/extract_pnv_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
La edición sale de los metadatos del PDF.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402

import fitz  # noqa: E402

PAGINAS = 35

# Por edición: la fecha de creación del PDF.
EDICIONES = {
    "20190416": {
        "clave": "abril",
        "elecciones": "Elecciones generales · 28 de abril de 2019",
        "subtitulo": "Programa para las elecciones generales del 28 de abril de 2019",
        "pdf": "/programas/pnv-programa-28a-2019.pdf",
        "fuentePdf": "https://www.eaj-pnv.eus/es/adjuntos-documentos/19093/pdf/programa-electoral-elecciones-generales-2019",
        "fechaPdf": "2019-04-16",
        "analisis": "Análisis de la XII legislatura (2016-2019)",
    },
    "20191029": {
        "clave": "noviembre",
        "elecciones": "Elecciones generales · 10 de noviembre de 2019",
        "subtitulo": "Programa para las elecciones generales del 10 de noviembre de 2019",
        "pdf": "/programas/pnv-programa-10n-2019.pdf",
        "fuentePdf": "https://www.eaj-pnv.eus/es/adjuntos-documentos/19437/pdf/programa-electoral-elecciones-generales-2019-10n",
        "fechaPdf": "2019-10-29",
        "analisis": "Análisis de las legislaturas XII y XIII (2016-2019)",
        "observaciones": [
            "Repite 131 de las 132 propuestas del programa del 28 de abril; falta la transferencia de la "
            "autopista AP-68 en régimen de concesión.",
        ],
    },
}

# Capítulos 2 a 14: título del bloque y categoría base. «Horizonte económico» solo analiza la coyuntura:
# no tiene propuestas, así que su texto va a la presentación y no es un bloque.
BLOQUES = [
    ("Las personas como eje: más autogobierno y Agenda 2030", "territorio"),
    ("Máximo respeto y avance en derechos y libertades", "democracia"),
    None,
    ("Políticas sociales para reducir la desigualdad", "social"),
    ("Pensiones justas y dignas", "social"),
    ("Sostenibilidad energética y medio ambiente", "energia"),
    ("Educación y formación profesional", "educacion"),
    ("Europa", "exterior"),
    ("Estabilidad para un crecimiento económico y social", "fiscalidad"),
    ("Industria, sectores económicos, innovación e internacionalización", "innovacion"),
    ("El empleo, un reto de primer orden", "empleo"),
    ("Infraestructuras de transporte para el desarrollo sostenible", "infraestructuras"),
    ("Ética y transparencia en la acción política e institucional", "democracia"),
]

# Excepciones a la categoría del bloque, por el principio del texto de la propuesta.
CATEGORIA_TEXTO = {
    "Adecuación de la Administración de Justicia": "justicia",
    "Transferencia en materia penitenciaria": "justicia",
    "Violencia machista": "seguridad",
    "Reforma del Código Penal": "justicia",
    "Dignidad en el final de la vida": "sanidad",
    "Plena aplicación de la Ley de la Memoria": "identidad",
    "Legislaciones excepcionales": "justicia",
    "Respeto a las lenguas cooficiales": "identidad",
    "Prevención, persecución y reparación": "justicia",
    "Jurisdicción universal": "justicia",
    "No a la cadena perpetua": "justicia",
    "Adopción de una política europea de inmigración": "inmigracion",
    "Adopción de medidas para una equitativa distribución": "inmigracion",
    "Garantizar el principio de no devolución": "inmigracion",
    "Garantizar los derechos de las personas migrantes": "inmigracion",
    "Lucha contra la pena de muerte": "exterior",
    "Ley integral contra la trata": "justicia",
    "Ratificación de instrumentos internacionales": "exterior",
    "Una política exterior comprometida": "exterior",
    "Cumplimiento de los compromisos de cooperación": "exterior",
    "La transferencia de las competencias pendientes en el área de sanidad": "sanidad",
    "Impulso a la investigación y mejora en prestaciones": "sanidad",
    "Agua. Regadíos": "infraestructuras",
    "Modificar la Ley de Garantía de Unidad de Mercado": "administracion",
    "Afrontar los retos de la tecnología Blockchain": "innovacion",
    "Sector primario": "rural",
    "Igualdad de género en la toma de decisiones": "empleo",
    "Implantación de la Formación Profesional Dual": "educacion",
}

# Cifras (solo compromisos), plazos y derogaciones. La medida se busca por un texto que solo ella tiene;
# «en» limita una entrada a una de las dos ediciones.
CIFRAS = [
    {"valor": "3 %", "unidad": "tope", "texto": "recuperar el límite a la disposición del Fondo de Reserva de las Pensiones", "contexto": "recuperando el tope del 3%"},
    {"valor": "40 %", "unidad": "menos de emisiones", "texto": "reducción de los gases de efecto invernadero en 2030 respecto a 1990, a nivel europeo", "contexto": "reducción de un 40% de GEI"},
    {"valor": "32 %", "unidad": "de renovables", "texto": "cuota de energías renovables en 2030, a nivel europeo", "contexto": "cuota del 32% sobre el total"},
    {"valor": "36 meses", "unidad": "de cobertura", "texto": "límite máximo de la cobertura por desempleo", "contexto": "hasta un máximo de 36 meses"},
    {"valor": "18 meses", "unidad": "como máximo", "texto": "límite acumulado de las becas de primer empleo por persona joven", "contexto": "un acumulado de 18 meses"},
]
PLAZOS: list[dict] = [
    {"plazo": "Con urgencia", "texto": "Asumir la gestión de los centros penitenciarios radicados en Euskadi", "prueba": "Transferencia urgente, tal y como"},
    {"plazo": "Con urgencia", "texto": "Descarbonizar de forma progresiva el transporte público", "prueba": "Resulta urgente adoptar medidas para la descarbonización"},
    {"plazo": "Para 2030", "texto": "Cumplir los objetivos europeos de emisiones, renovables y eficiencia", "prueba": "en el año 2030 a nivel europeo"},
    {"plazo": "Para 2050", "texto": "Gas como combustible de transición hacia un modelo libre de emisiones", "prueba": "modelo libre de emisiones en 2050"},
]
ORDEN_PLAZOS = ["Con urgencia", "Para 2030", "Para 2050"]
DEROGA = {
    "Volveremos a presentar una iniciativa para la derogación": "Prisión permanente revisable",
    "Derogar los efectos indeseados de la ley 23/2013": "Efectos indeseados de la Ley 23/2013 del Factor de Sostenibilidad de las pensiones",
    "la derogación de la llamada": "«Ley Berlusconi» (artículo 324 de la Ley de Enjuiciamiento Criminal)",
}


def limpiar(texto: str) -> str:
    texto = texto.replace("ﬁ", "fi").replace("ﬂ", "fl").replace(" ", " ").replace("\t", " ")
    texto = texto.replace("­", "-")
    return re.sub(r" +", " ", texto).strip()


def ligaduras(texto: str) -> str:
    """Algunas páginas dejan un hueco tras la ligadura «fi» («fi nanciación», «sufi - ciencia»)."""
    texto = texto.replace("EAJ- PNV", "EAJ-PNV").replace("PODE- MOS", "PODEMOS")
    return re.sub(r"fi (?:- )?(?=[a-záéíóúñ])", "fi", texto)


def unir(lineas: list[str]) -> str:
    out = ""
    for ln in lineas:
        if not out:
            out = ln
        elif re.search(r"[^\W\d]-$", out) and ln[0].islower():
            out = out[:-1] + ln
        else:
            out += " " + ln
    return ligaduras(re.sub(r" +", " ", out).strip())


class Parrafos:
    """Junta líneas en párrafos: un salto de más de 16 pt, o una viñeta, abre un párrafo nuevo."""

    def __init__(self):
        self.grupos: list[list[str]] = []
        self.ultimo = None

    def linea(self, fila):
        texto = fila["texto"]
        vineta = re.match(r"^[•▪–-] ", texto)
        if vineta:
            texto = "– " + texto[2:].strip()
        mismo = self.ultimo is not None and self.ultimo[0] == fila["columna"]
        salto = mismo and fila["y"] - self.ultimo[1] > 17
        # Al cambiar de columna, un punto final cierra el párrafo.
        otra = not mismo and self.grupos and self.grupos[-1][-1].endswith((".", ":"))
        if not self.grupos or vineta or salto or otra:
            self.grupos.append([])
        self.grupos[-1].append(texto)
        self.ultimo = (fila["columna"], fila["y"])

    def texto(self) -> str:
        return "\n\n".join(unir(g) for g in self.grupos if g)


def paginas_de(doc: fitz.Document):
    """De cada página, el título de capítulo que abre (si lo abre) y sus filas en orden de lectura."""
    for pno in range(4, len(doc) + 1):
        lineas, marcas, titulo, abre = [], [], [], False
        for b in doc[pno - 1].get_text("dict")["blocks"]:
            for linea in b.get("lines", []):
                spans = [s for s in linea["spans"] if s["text"].strip()]
                if not spans:
                    continue
                fuente, tam = spans[0]["font"], round(spans[0]["size"])
                x, y = linea["bbox"][0], linea["bbox"][1]
                texto = limpiar("".join(s["text"] for s in linea["spans"]))
                if fuente.startswith("Brandon"):
                    if texto == "›" and tam == 30:
                        abre = True
                    elif texto == "›" and tam == 21:
                        marcas.append((x, y))
                    elif tam == 13 and y < 160:
                        titulo.append((y, texto))
                    continue
                if not fuente.startswith("AvenirNext") or tam != 9:
                    continue
                negrita = ""
                for s in linea["spans"]:
                    if "DemiBold" not in s["font"] and s["text"].strip():
                        break
                    negrita += s["text"]
                lineas.append({"pagina": pno, "x": x, "y": y, "texto": texto, "negrita": limpiar(negrita)})
        if titulo and titulo[0][1].startswith("10 RAZONES"):
            return
        origen = {}
        for lado in (0, 1):
            xs = [f["x"] for f in lineas if (f["x"] >= 280) == bool(lado)] + [m[0] for m in marcas if (m[0] >= 280) == bool(lado)]
            if xs:
                origen[lado] = min(xs)
        # Una columna que solo continúa una propuesta está entera sangrada: la otra dice dónde está su margen.
        if len(origen) == 2:
            if origen[1] - origen[0] > 272:
                origen[1] -= 14
            elif origen[1] - origen[0] < 253:
                origen[0] -= 14
        filas = []
        for f in sorted(lineas, key=lambda f: (f["x"] >= 280, f["y"], f["x"])):
            lado = int(f["x"] >= 280)
            f["columna"] = (pno, lado)
            f["sangrada"] = f["x"] - origen[lado] > 8
            f["marca"] = f["sangrada"] and any(int(mx >= 280) == lado and 5 < f["y"] - my < 14 for mx, my in marcas)
            filas.append(f)
        usadas = sum(f["marca"] for f in filas)
        assert usadas == len(marcas), f"Página {pno}: {len(marcas)} marcas «›», {usadas} líneas con marca"
        yield pno, " ".join(t for _, t in sorted(titulo)) if abre else None, filas


def extraer(doc: fitz.Document):
    capitulos, apartados = [], []
    presentacion = Parrafos()
    actual = None
    for pno, titulo, filas in paginas_de(doc):
        if titulo:
            capitulos.append({"pagina": pno, "original": limpiar(titulo), "intro": Parrafos()})
            actual = None
        if not capitulos:
            continue
        for f in filas:
            if len(capitulos) == 1:
                presentacion.linea(f)
                continue
            bloque = len(capitulos) - 1
            compromiso = (bloque == 1 and not f["sangrada"] and f["negrita"] == f["texto"]
                          and f["texto"].startswith("EAJ-PNV"))
            if f["marca"] or compromiso:
                actual = {"bloque": bloque, "pagina": pno, "parrafos": Parrafos(), "entradilla": [],
                          "titulando": not compromiso, "compromiso": compromiso}
                apartados.append(actual)
            elif actual and actual["compromiso"]:
                salto = actual["parrafos"].ultimo[0] == f["columna"] and f["y"] - actual["parrafos"].ultimo[1] > 17
                if salto or f["negrita"] != f["texto"]:
                    actual = None
            elif actual and not f["sangrada"]:
                actual = None
            if actual:
                actual["parrafos"].linea(f)
                if actual["titulando"]:
                    if f["negrita"]:
                        actual["entradilla"].append(f["negrita"])
                    actual["titulando"] = f["negrita"] == f["texto"]
            else:
                capitulos[-1]["intro"].linea(f)
    assert len(capitulos) == 14, f"Capítulos: {[c['original'] for c in capitulos]}"
    return presentacion.texto(), capitulos, apartados


def acortar(titulo: str) -> str:
    titulo = titulo.strip().rstrip(" .:,;")
    if len(titulo) <= 120:
        return titulo
    return titulo[:117].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def construir(pdf: str) -> dict:
    doc = fitz.open(pdf)
    assert len(doc) == PAGINAS, f"Esperadas {PAGINAS} páginas, hay {len(doc)}"
    edicion = EDICIONES[doc.metadata["creationDate"][2:10]]
    presentacion, capitulos, apartados = extraer(doc)

    bloques, secciones, medidas = [], [], []
    numero_de = {}
    for capitulo_n, (capitulo, bloque) in enumerate(zip(capitulos[1:], BLOQUES), 1):
        propias = any(a["bloque"] == capitulo_n for a in apartados)
        if bloque is None:
            assert not propias, f"El capítulo {capitulo['original']} tiene propuestas"
            presentacion += "\n\n" + capitulo["intro"].texto()
            continue
        titulo = bloque[0]
        i = numero_de[capitulo_n] = len(bloques) + 1
        bloques.append({"id": i, "titulo": titulo, "tituloMayus": capitulo["original"], "lema": "", "cita": "",
                        "intro": "", "pagina": capitulo["pagina"]})
        secciones.append({"id": f"{i}.1", "bloque": i, "titulo": titulo, "tituloFrase": titulo,
                          "intro": capitulo["intro"].texto(), "pagina": capitulo["pagina"], "subapartados": []})

    for n, a in enumerate(apartados, 1):
        b = numero_de[a["bloque"]]
        texto = a["parrafos"].texto()
        entradilla = unir(a["entradilla"])
        titulo = acortar(entradilla or re.split(r"\n\n|(?<=[a-záéíóúñ”\)])\. ", texto)[0])
        categoria = next((c for inicio, c in CATEGORIA_TEXTO.items() if texto.startswith(inicio)), BLOQUES[a["bloque"] - 1][1])
        medidas.append({
            "n": n, "bloque": b, "seccion": f"{b}.1", "subapartado": None, "pagina": a["pagina"],
            "titulo": titulo, "tituloFrase": titulo, "texto": texto, "oculta": False, "categoria": categoria,
            "colectivos": coincidencias(texto, COLECTIVOS), "palancas": coincidencias(texto, PALANCAS),
            "territorios": coincidencias(texto, TERRITORIOS), "cifras": [], "plazo": None, "deroga": None,
        })

    def buscar(prueba: str) -> dict:
        halladas = [m for m in medidas if prueba in m["texto"]]
        assert len(halladas) == 1, f"«{prueba}» está en {len(halladas)} medidas"
        return halladas[0]

    cifras, plazos = [], []
    for cifra in CIFRAS:
        if edicion["clave"] not in cifra.get("en", ("abril", "noviembre")):
            continue
        medida = buscar(cifra["contexto"])
        frase = frase_con(medida["texto"], cifra["contexto"])
        if frase not in medida["cifras"]:
            medida["cifras"].append(frase)
        cifras.append({**{k: v for k, v in cifra.items() if k != "en"}, "medida": medida["n"]})
    for plazo in PLAZOS:
        if edicion["clave"] not in plazo.get("en", ("abril", "noviembre")):
            continue
        medida = buscar(plazo["prueba"])
        medida["plazo"] = plazo["plazo"]
        plazos.append({"plazo": plazo["plazo"], "texto": plazo["texto"], "medida": medida["n"]})
    for prueba, ley in DEROGA.items():
        medida = buscar(prueba)
        assert "derog" in medida["texto"].lower(), f"La medida {medida['n']} no dice «derog»"
        medida["deroga"] = ley

    return {
        "id": "eaj-pnv", "partido": "Partido Nacionalista Vasco", "siglas": "EAJ-PNV",
        "color": "#2e8b57", "colorClaro": "#cbe2d5", "comunidad": "País Vasco", "vacio": False,
        "programa": "Programa electoral 2019-2023",
        "subtitulo": edicion["subtitulo"], "elecciones": edicion["elecciones"],
        "pdf": edicion["pdf"], "fuentePdf": edicion["fuentePdf"], "paginas": PAGINAS, "fechaPdf": edicion["fechaPdf"],
        "unidadMedida": "propuesta", "unidadMedidas": "propuestas",
        "observaciones": [
            "El programa no numera sus propuestas: aquí cada punto «›» es una propuesta, y en el capítulo de "
            "autogobierno cada compromiso en negrita, numeradas por su orden.",
            "El capítulo «Horizonte económico» no tiene propuestas: su texto está en la presentación.",
            *edicion.get("observaciones", []),
        ],
        "presentacion": {"titulo": edicion["analisis"], "texto": presentacion},
        "cifras": cifras, "plazos": plazos,
        "ordenPlazos": [p for p in ORDEN_PLAZOS if any(x["plazo"] == p for x in plazos)], "verbos": [],
        "bloques": bloques, "secciones": secciones, "medidas": medidas,
    }


def main():
    args = sys.argv[1:]
    programa = construir(args[0])
    with open(args[1], "w", encoding="utf-8", newline="\n") as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write("\n")
    if "--depurar" in args:
        with open(args[args.index("--depurar") + 1], "w", encoding="utf-8") as volcado:
            for s in programa["secciones"]:
                volcado.write(f"== {s['id']} {s['titulo']}\n{s['intro']}\n\n")
            for m in programa["medidas"]:
                volcado.write(f"#{m['n']} b{m['bloque']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n\n")
    print(f"{len(programa['medidas'])} propuestas, {len(programa['bloques'])} bloques")


if __name__ == "__main__":
    main()
