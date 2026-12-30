"""Extrae los programas de EAJ-PNV para las generales del 20 de diciembre de 2015 y del 26 de junio de 2016.

Los dos PDF son oficiales (eaj-pnv.eus) y tienen la misma maqueta (MyriadPro, hoja apaisada):
- Presentación: «EAJ-PNV, LEHENIK EUSKADI». Después, «Retos y riesgos» y «Nuestra apuesta», en prosa.
- Propuestas: diez apartados («1.- Un nuevo modelo productivo…», LightCond 18 pt), cada uno un bloque.
- Cada propuesta empieza con su número «1)» en una línea cuya primera pieza es MyriadPro-Regular 14 pt;
  su texto va sangrado. La prosa del apartado queda al margen.
- El apartado 10 no numera: sus cinco compromisos son viñetas «•», y cada una es una propuesta.
  Las viñetas de los apartados 7 y 9 son objetivos de la introducción, no propuestas.
- En el PDF de 2015 las páginas pares están desplazadas 43 pt a la derecha (la cabecera va a la izquierda).

Uso: python scripts/extract_pnv_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
El año sale del número de páginas del PDF.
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

TOTAL_MEDIDAS = 94
POR_BLOQUE = [7, 11, 11, 5, 8, 9, 12, 21, 5, 5]

EDICIONES = {
    42: {
        "pagina_presentacion": 5,
        "elecciones": "Elecciones generales · 20 de diciembre de 2015",
        "subtitulo": "Programa para las elecciones generales del 20 de diciembre de 2015",
        "pdf": "/programas/pnv-lehenik-euskadi-2015.pdf",
        "fuentePdf": "https://www.eaj-pnv.eus/es/adjuntos-documentos/17970/pdf/programa-electoral-2015",
        "fechaPdf": "2015-12-03",
    },
    37: {
        "pagina_presentacion": 4,
        "elecciones": "Elecciones generales · 26 de junio de 2016",
        "subtitulo": "Programa para las elecciones generales del 26 de junio de 2016",
        "pdf": "/programas/pnv-lehenik-euskadi-2016.pdf",
        "fuentePdf": "https://www.eaj-pnv.eus/es/adjuntos-documentos/18191/pdf/programa-eaj-pnv-elecciones-generales-2016",
        "fechaPdf": "2016-05-27",
        "observaciones": ["Las propuestas repiten el texto del programa del 20 de diciembre de 2015."],
    },
}

BLOQUES = [
    ("Un nuevo modelo productivo: industria e innovación", "innovacion"),
    ("Estabilidad económica compatible con la protección social", "fiscalidad"),
    ("Un nuevo sistema de relaciones laborales", "empleo"),
    ("Pensiones justas y dignas", "social"),
    ("Políticas sociales avanzadas y sostenibles", "social"),
    ("Infraestructuras con criterios de proximidad y sostenibilidad", "infraestructuras"),
    ("Compromiso decidido con el medio ambiente", "energia"),
    ("Máximo respeto y avance en derechos y libertades", "justicia"),
    ("Ética y transparencia en la acción política e institucional", "democracia"),
    ("Nuevo estatus político para Euskadi", "territorio"),
]

# Excepciones a la categoría del bloque, por (bloque, número dentro del bloque).
CATEGORIA_MEDIDA = {
    (1, 3): "rural",
    (2, 3): "administracion",
    (2, 11): "territorio",
    (3, 6): "educacion",
    (5, 1): "educacion",
    (5, 2): "educacion",
    (5, 3): "sanidad",
    (5, 4): "sanidad",
    (5, 6): "sanidad",
    (7, 12): "exterior",
    (8, 3): "democracia",
    (8, 4): "democracia",
    (8, 5): "seguridad",
    (8, 6): "sanidad",
    (8, 7): "identidad",
    (8, 12): "inmigracion",
    (8, 13): "inmigracion",
    (8, 14): "inmigracion",
    (8, 15): "inmigracion",
    (8, 16): "inmigracion",
    (8, 17): "exterior",
    (8, 19): "exterior",
    (8, 20): "exterior",
    (8, 21): "exterior",
}

# Las 94 propuestas dicen lo mismo en los dos años, así que estas tablas valen para las dos ediciones.
CIFRAS = [
    {"valor": "3 %", "unidad": "del PIB en I+D+i", "texto": "acercar el gasto en I+D+i al de las 25 regiones europeas más relevantes", "contexto": "que superan el 3% del PIB", "medida": 1},
    {"valor": "30/70", "unidad": "reparto del ajuste", "texto": "30 % del ajuste del déficit para el gobierno central y 70 % para comunidades y ámbito local", "contexto": "30% gobierno central, 70% comunidades autónomas", "medida": 9},
    {"valor": "18 meses", "unidad": "como máximo", "texto": "límite acumulado de las becas formativas por persona joven", "contexto": "un acumulado de 18 meses", "medida": 23},
    {"valor": "800 €", "unidad": "al mes", "texto": "salario mínimo al final de la legislatura", "contexto": "un mínimo mensual de 800 euros", "medida": 25},
    {"valor": "36 meses", "unidad": "de prestación", "texto": "límite máximo para el cobro de la prestación por desempleo", "contexto": "hasta un máximo de 36 meses", "medida": 26},
    {"valor": "80 %", "unidad": "viudedad", "texto": "cuantía de la pensión sobre los ingresos del cónyuge fallecido", "contexto": "hasta alcanzar el 80% de los ingresos", "medida": 32},
    {"valor": "2.000 €", "unidad": "al año", "texto": "máximo exento de cotización en las aportaciones empresariales a planes de pensiones", "contexto": "un máximo de 2.000 euros anuales", "medida": 34},
    {"valor": "50 %", "unidad": "dependencia", "texto": "parte de la financiación que corresponde al Gobierno Central", "contexto": "compartida al 50% con el Gobierno Central", "medida": 39},
]
PLAZOS = [
    {"plazo": "Con urgencia", "texto": "Transferir a Euskadi las competencias en materia penitenciaria", "medida": 65},
    {"plazo": "Al final de la legislatura", "texto": "Salario mínimo de 800 euros al mes", "medida": 25},
    {"plazo": "En 2019", "texto": "Llegada de la Alta Velocidad a Euskadi", "medida": 49},
]
ORDEN_PLAZOS = ["Con urgencia", "Al final de la legislatura", "En 2019"]
DEROGA = {
    66: "Ley Orgánica de Protección de la Seguridad Ciudadana («ley mordaza»)",
    72: "Legislación antiterrorista",
}


def limpiar(texto: str) -> str:
    texto = texto.replace("ﬁ", "fi").replace("ﬂ", "fl").replace(" ", " ").replace("\t", " ")
    texto = "".join(c if c.isprintable() or c.isspace() else " " for c in texto)  # el tabulador tras 1) es un control
    return re.sub(r" +", " ", texto).strip()


def unir(lineas: list[str]) -> str:
    out = ""
    for ln in lineas:
        if not out:
            out = ln
        elif re.search(r"[^\W\d]-$", out) and ln[0].islower():
            out = out[:-1] + ln
        else:
            out += " " + ln
    return out.strip()


class Parrafos:
    """Junta líneas en párrafos: un salto de más de 16 pt, o una viñeta, abre un párrafo nuevo."""

    def __init__(self):
        self.grupos: list[list[str]] = []
        self.ultimo = None

    def linea(self, fila):
        texto = fila["texto"]
        vineta = texto.startswith("•")
        if vineta:
            texto = "– " + texto.lstrip("• ")
        salto = self.ultimo is not None and self.ultimo[0] == fila["pagina"] and fila["y"] - self.ultimo[1] > 16
        # Al cambiar de página, un punto final cierra el párrafo.
        otra = (self.ultimo is not None and self.ultimo[0] != fila["pagina"]
                and self.grupos and self.grupos[-1][-1].rstrip().endswith((".", ":")))
        if not self.grupos or vineta or salto or otra:
            self.grupos.append([])
        self.grupos[-1].append(texto)
        # La línea del número usa un cuerpo mayor (14 pt) y la siguiente queda más lejos de su borde superior.
        self.ultimo = (fila["pagina"], fila["y"] + (3 if fila["tam"] == 14.0 else 0))

    def texto(self) -> str:
        return "\n\n".join(unir(g) for g in self.grupos if g)


def filas_de(doc: fitz.Document) -> list[dict]:
    filas = []
    for pno, page in enumerate(doc, 1):
        lineas = []
        izquierda = False
        for b in page.get_text("dict")["blocks"]:
            for linea in b.get("lines", []):
                spans = [s for s in linea["spans"] if s["text"].strip()]
                if not spans:
                    continue
                fuente, tam = spans[0]["font"], round(spans[0]["size"], 1)
                if fuente.startswith("Brooklyn"):
                    izquierda = izquierda or linea["bbox"][0] < 100
                    continue
                if fuente == "MyriadPro-Cond" and tam == 12.0:  # número de página
                    continue
                texto = limpiar("".join(s["text"] for s in linea["spans"]))
                if texto:
                    lineas.append({"pagina": pno, "x": linea["bbox"][0], "y": linea["bbox"][1], "fuente": fuente,
                                   "tam": tam, "texto": texto})
        for fila in sorted(lineas, key=lambda f: (round(f["y"]), f["x"])):
            if izquierda:
                fila["x"] -= 43
            filas.append(fila)
    return filas


def extraer(doc: fitz.Document):
    edicion = EDICIONES[len(doc)]
    filas = filas_de(doc)

    presentacion = Parrafos()
    for f in filas:
        if f["pagina"] == edicion["pagina_presentacion"] and f["tam"] == 11.0:
            presentacion.linea(f)

    bloques, secciones, apartados = [], [], []
    numero = 0  # bloque en curso
    intro = actual = None
    cabecera_abierta = False
    # «Retos y riesgos» también numera tres apartados «1.-»: las propuestas empiezan tras su portadilla.
    portadilla = next(f["pagina"] for f in filas if f["tam"] == 64.0 and f["texto"].startswith("PROPUESTAS PARA"))
    for f in (f for f in filas if f["pagina"] > portadilla):
        es_cabecera = f["fuente"] == "MyriadPro-LightCond" and f["tam"] == 18.0
        inicio = es_cabecera and re.match(r"(\d+)\.- ", f["texto"])
        if inicio and int(inicio.group(1)) == numero + 1:
            numero += 1
            intro, actual, cabecera_abierta = Parrafos(), None, True
            bloques.append({"pagina": f["pagina"], "original": f["texto"][inicio.end():], "intro": intro})
            continue
        if not numero:
            continue
        if es_cabecera and cabecera_abierta:  # segunda línea del título
            bloques[-1]["original"] += " " + f["texto"]
            continue
        cabecera_abierta = False
        if f["tam"] > 14.0:  # contraportada y portadillas
            continue
        marca = re.match(r"(\d+)\) ?", f["texto"]) if f["x"] < 120 else None
        vineta = numero == 10 and f["texto"].startswith("•") and f["x"] < 120
        if marca or vineta:
            texto = f["texto"][marca.end():] if marca else f["texto"].lstrip("• ")
            actual = {"bloque": numero, "pagina": f["pagina"], "parrafos": Parrafos(),
                      "numero": int(marca.group(1)) if marca else None}
            apartados.append(actual)
            actual["parrafos"].linea({**f, "texto": texto})
        elif actual and f["x"] > 115:
            actual["parrafos"].linea(f)
        else:
            actual = None
            intro.linea(f)

    assert len(bloques) == 10, f"Esperados 10 apartados, hay {len(bloques)}"
    cuenta = [sum(a["bloque"] == b for a in apartados) for b in range(1, 11)]
    assert cuenta == POR_BLOQUE, f"Propuestas por apartado: {cuenta}"
    for b in range(1, 10):
        numeros = [a["numero"] for a in apartados if a["bloque"] == b]
        assert numeros == list(range(1, len(numeros) + 1)), f"Apartado {b}: numeración {numeros}"
    return edicion, presentacion.texto(), bloques, apartados


def titulo_de(texto: str) -> str:
    primera = re.split(r"\n\n|(?<=[a-záéíóúñ”\)])\. ", texto)[0].strip().rstrip(".:")
    if len(primera) <= 120:
        return primera
    return primera[:117].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def construir(pdf: str) -> dict:
    doc = fitz.open(pdf)
    edicion, presentacion, crudos, apartados = extraer(doc)
    paginas = len(doc)
    assert len(apartados) == TOTAL_MEDIDAS

    bloques, secciones, medidas = [], [], []
    for i, (crudo, (titulo, _)) in enumerate(zip(crudos, BLOQUES), 1):
        bloques.append({"id": i, "titulo": titulo, "tituloMayus": crudo["original"], "lema": "", "cita": "",
                        "intro": "", "pagina": crudo["pagina"]})
        secciones.append({"id": f"{i}.1", "bloque": i, "titulo": titulo, "tituloFrase": titulo,
                          "intro": crudo["intro"].texto(), "pagina": crudo["pagina"], "subapartados": []})

    local = {}
    for n, a in enumerate(apartados, 1):
        b = a["bloque"]
        local[b] = local.get(b, 0) + 1
        texto = a["parrafos"].texto()
        titulo = titulo_de(texto)
        deroga = DEROGA.get(n)
        if deroga:
            assert "derog" in texto.lower(), f"La medida {n} no dice «derog»"
        medidas.append({
            "n": n, "bloque": b, "seccion": f"{b}.1", "subapartado": None, "pagina": a["pagina"],
            "titulo": titulo, "tituloFrase": titulo, "texto": texto, "oculta": False,
            "categoria": CATEGORIA_MEDIDA.get((b, local[b]), BLOQUES[b - 1][1]),
            "colectivos": coincidencias(texto, COLECTIVOS), "palancas": coincidencias(texto, PALANCAS),
            "territorios": coincidencias(texto, TERRITORIOS), "cifras": [], "plazo": None, "deroga": deroga,
        })

    for cifra in CIFRAS:
        medida = medidas[cifra["medida"] - 1]
        assert cifra["contexto"] in medida["texto"], f"Cifra no literal en la medida {cifra['medida']}: {cifra['contexto']}"
        frase = frase_con(medida["texto"], cifra["contexto"])
        if frase not in medida["cifras"]:
            medida["cifras"].append(frase)
    for plazo in PLAZOS:
        medidas[plazo["medida"] - 1]["plazo"] = plazo["plazo"]

    return {
        "id": "eaj-pnv", "partido": "Partido Nacionalista Vasco", "siglas": "EAJ-PNV",
        "color": "#2e8b57", "colorClaro": "#cbe2d5",
        **({"resultados": ["pnv"]} if paginas == 42 else {}),
        "comunidad": "País Vasco", "vacio": False,
        "programa": "Lehenik Euskadi, es lo que importa",
        "subtitulo": edicion["subtitulo"], "elecciones": edicion["elecciones"],
        "pdf": edicion["pdf"], "fuentePdf": edicion["fuentePdf"], "paginas": paginas, "fechaPdf": edicion["fechaPdf"],
        "unidadMedida": "propuesta", "unidadMedidas": "propuestas",
        "observaciones": [
            "El programa numera sus propuestas desde el 1 en cada apartado: aquí van numeradas del 1 al 94. "
            "El apartado 10 no las numera, y cada una de sus cinco viñetas es una propuesta.",
            *edicion.get("observaciones", []),
        ],
        "presentacion": {"titulo": "EAJ-PNV, Lehenik Euskadi", "texto": presentacion},
        "cifras": CIFRAS, "plazos": PLAZOS, "ordenPlazos": ORDEN_PLAZOS, "verbos": [],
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
            for m in programa["medidas"]:
                volcado.write(f"#{m['n']} b{m['bloque']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n\n")
    print(f"{len(programa['medidas'])} propuestas, {len(programa['bloques'])} bloques")


if __name__ == "__main__":
    main()
