"""Lo que comparten los extractores de los programas de UCD de 1977 y 1979 (`extract_ucd_1977.py`,
`extract_ucd_1979.py`).

Los dos programas son escaneos sin capa de texto. Su texto es una transcripción revisada del OCR de Windows
(`scripts/data/<año>/generales/ucd-transcripcion.txt`): una línea impresa por línea, «## n» abre la página n del
PDF de este sitio, una línea en blanco separa dos párrafos y «§ » marca un rótulo que el folleto imprime en el
margen. Este módulo trocea la transcripción en bloques, apartados y párrafos, y escribe el JSON del programa a
partir de la tabla de propuestas de cada año.

Cada párrafo tiene un código «b.s.k»: bloque, apartado y párrafo k del apartado. Las tablas de cada año usan estos
códigos, que solo cambian si cambia la transcripción.
"""
from __future__ import annotations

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
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_2023_common import EXTRA_COLECTIVOS, EXTRA_PALANCAS, EXTRA_TERRITORIOS  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]

TERRITORIOS = dict(EXTRA_TERRITORIOS)
TERRITORIOS.update({
    'Gibraltar': r'\bGibraltar\b|\bPeñón\b',
    'Mediterráneo': r'\bMediterr[aá]neo\b',
    'Magreb': r'\bMogreb\b|\bMagreb\b',
    'Canarias': r'\bCanari[ao]s?\b',
    'Baleares': r'\bBalear(es)?\b',
    'Iberoamérica': r'\bIberoam[eé]rica\w*|\bHispanoam[eé]rica\w*|\bhispanoamerican\w*',
    'Estados Unidos': r'\bEstados Unidos\b|\bnorteamerican\w*',
    'Unión Soviética': r'\bUni[oó]n Sovi[eé]tica\b|\bpa[ií]ses del Este\b',
})
# En 1977 y 1979 los programas dicen «minusválidos», «subnormales», «deficientes» y «marginados».
COLECTIVOS = dict(EXTRA_COLECTIVOS)
COLECTIVOS['discapacidad'] += r'|\bminusv[aá]lid\w*|\bsubnormales\b|\bdeficientes\b'
# Expresiones que las palabras clave leen mal.
FALSOS = [r'Comunidades Aut[oó]nomas', r'comunidades aut[oó]nomas', r'Comunidad(es)? Econ[oó]mica', r'Comunidades Europeas',
          r'Comunidad Hisp[aá]nica', r'Comunidad Iberoamericana', r'Comunidad [Ii]nternacional', r'trabajadores aut[oó]nomos']


def coincidencias(texto: str, patrones: dict[str, str]) -> list[str]:
    for falso in FALSOS:
        texto = re.sub(falso, ' ', texto)
    return [nombre for nombre, patron in patrones.items() if re.search(patron, texto, re.IGNORECASE)]


def leer_transcripcion(path: Path) -> list[tuple[int, str]]:
    """Las líneas con su página; '' marca un cambio de párrafo. Los números de página impresos no cuentan."""
    lineas: list[tuple[int, str]] = []
    pagina = 0
    for bruta in path.read_text(encoding='utf-8').splitlines():
        texto = bruta.strip()
        marca = re.fullmatch(r'## (\d+)', texto)
        if marca:
            pagina = int(marca.group(1))
            continue
        if texto.startswith('#') or re.fullmatch(r'\d{1,2}', texto):
            continue
        lineas.append((pagina, texto))
    return lineas


def unir(lineas: list[str]) -> str:
    """Une las líneas impresas de un párrafo: el guion de fin de línea se quita y la raya de lista es «– »."""
    texto = ''
    for linea in lineas:
        linea = re.sub(r'^—\s*', '– ', linea)
        if re.search(r'[A-Za-zÁÉÍÓÚÑáéíóúñ]-$', texto):
            texto = texto[:-1] + linea
        else:
            texto = f'{texto} {linea}' if texto else linea
    return re.sub(r' {2,}', ' ', texto).strip()


@dataclass
class Apartado:
    bloque: int
    numero: int
    titulo: str
    pagina: int
    parrafos: list[tuple[int, str]] = field(default_factory=list)


def trocear(lineas: list[tuple[int, str]], inicio: str, fin: str, bloques: list[str],
            es_apartado) -> list[Apartado]:
    """Los apartados del programa entre la línea `inicio` y la línea `fin` (sin ella).

    `bloques` son las primeras líneas de los títulos de bloque (en el orden del folleto). `es_apartado(texto)`
    devuelve el título del apartado si el párrafo de una línea `texto` es el título de un apartado. Un bloque sin
    títulos de apartado tiene un solo apartado con el título del bloque.
    """
    a = next(k for k, (_, t) in enumerate(lineas) if t == inicio)
    b = next(k for k, (_, t) in enumerate(lineas) if t == fin and k > a)
    # Párrafos: (página de su primera línea, [líneas]). Un cambio de página no corta un párrafo.
    parrafos: list[tuple[int, list[str]]] = []
    nuevo = True
    for pagina, texto in lineas[a:b]:
        if not texto:
            nuevo = True
            continue
        if (nuevo or texto.startswith('§') or texto in bloques
                or (parrafos and (parrafos[-1][1][-1].startswith('§') or parrafos[-1][1][-1] in bloques))):
            parrafos.append((pagina, []))
            nuevo = False
        parrafos[-1][1].append(texto)

    pendientes = list(bloques)
    apartados: list[Apartado] = []
    bloque = 0
    for pagina, partes in parrafos:
        texto = unir(partes)
        if pendientes and partes[0] == pendientes[0]:
            pendientes.pop(0)
            bloque += 1
            apartados.append(Apartado(bloque, 1, '', pagina))
            continue
        if bloque and apartados[-1].bloque == bloque and not apartados[-1].parrafos and not apartados[-1].titulo \
                and texto.upper() == texto and len(partes) == 1:
            continue  # segunda línea del título del bloque
        titulo = es_apartado(texto) if len(partes) == 1 else None
        if titulo:
            actual = apartados[-1]
            if actual.bloque == bloque and not actual.parrafos and not actual.titulo:
                actual.titulo = titulo
                actual.pagina = pagina
            else:
                apartados.append(Apartado(bloque, actual.numero + 1 if actual.bloque == bloque else 1, titulo, pagina))
            continue
        if not bloque:
            raise SystemExit(f'Texto antes del primer bloque: {texto!r}')
        apartados[-1].parrafos.append((pagina, texto))
    if pendientes:
        raise SystemExit(f'No se encontraron los bloques {pendientes}')
    return apartados


def parrafos_por_codigo(apartados: list[Apartado]) -> dict[str, tuple[int, str]]:
    return {f'{a.bloque}.{a.numero}.{k}': p for a in apartados for k, p in enumerate(a.parrafos, start=1)}


def volcar_parrafos(apartados: list[Apartado], path: Path) -> None:
    with open(path, 'w', encoding='utf-8') as f:
        for a in apartados:
            f.write(f'=== {a.bloque}.{a.numero} p.{a.pagina} {a.titulo}\n')
            for k, (pagina, texto) in enumerate(a.parrafos, start=1):
                f.write(f'[{a.bloque}.{a.numero}.{k}] p.{pagina} {texto}\n')


def titulo_corto(texto: str, maximo: int = 95) -> str:
    """Un título con las palabras de la propuesta: su primera frase, cortada en una coma o en «con objeto de»
    si es larga."""
    texto = re.sub(r'^– ', '', texto)
    frase = re.split(r'(?<=[a-záéíóúñ)])\. ', texto, maxsplit=1)[0].rstrip('.:;')
    if len(frase) > maximo:
        for corte in (r' con (?:objeto|el fin) de ', r' mediante ', r', ', r' que '):
            trozo = re.split(corte, frase, maxsplit=1)[0]
            if 25 <= len(trozo) <= maximo:
                frase = trozo
                break
        else:
            frase = frase[:maximo].rsplit(' ', 1)[0] + '…'
    return frase[:1].upper() + frase[1:]


def limpio(texto: str) -> str:
    """Sin la marca de la lista («– », «1. », «a) ») y con mayúscula inicial."""
    texto = re.sub(r'^(?:– |\d\)\s*|\d\.\s+|[a-c]\)\s+)', '', texto)
    return texto[:1].upper() + texto[1:]


def construir(*, apartados: list[Apartado], medidas_tabla: dict[str, tuple[str | None, str]], unir_tabla: dict[str, list[str]],
              titulos_apartado: dict[str, str], bloques_info: list[dict], cifras: list[tuple], plazos: list[tuple],
              orden_plazos: list[str], deroga: dict[str, str], total: int, cabecera: dict) -> tuple[dict, list[str]]:
    """El JSON del programa. `medidas_tabla`: código → (título o None para el título automático, categoría)."""
    parrafos = parrafos_por_codigo(apartados)
    unidos = {c for extra in unir_tabla.values() for c in extra}
    for codigo in list(medidas_tabla) + list(unidos) + list(unir_tabla) + [c[0] for c in cifras] + [p[0] for p in plazos] + list(deroga):
        if codigo not in parrafos:
            raise SystemExit(f'El párrafo {codigo} no existe')
    if len(medidas_tabla) != total:
        raise SystemExit(f'Hay {len(medidas_tabla)} propuestas y se esperaban {total}')
    orden = [c for c in parrafos if c in medidas_tabla]
    numero = {c: n for n, c in enumerate(orden, start=1)}

    # Los bloques y apartados que tienen propuestas, numerados de nuevo de forma correlativa.
    con_medidas = {c.rsplit('.', 1)[0] for c in orden}
    bloques_usados = sorted({int(c.split('.')[0]) for c in con_medidas})
    nuevo_bloque = {b: k for k, b in enumerate(bloques_usados, start=1)}
    nuevo_apartado: dict[str, str] = {}
    for b in bloques_usados:
        propios = [a for a in apartados if a.bloque == b and f'{a.bloque}.{a.numero}' in con_medidas]
        for k, a in enumerate(propios, start=1):
            nuevo_apartado[f'{a.bloque}.{a.numero}'] = f'{nuevo_bloque[b]}.{k}'

    medidas = []
    for codigo in orden:
        clave = codigo.rsplit('.', 1)[0]
        pagina, texto = parrafos[codigo]
        texto = '\n\n'.join([limpio(texto)] + [parrafos[extra][1] for extra in unir_tabla.get(codigo, [])])
        titulo, categoria = medidas_tabla[codigo]
        titulo = titulo or titulo_corto(parrafos[codigo][1])
        frases_cifra = [c[4] for c in cifras if c[0] == codigo]
        plazo = next((p[1] for p in plazos if p[0] == codigo), None)
        for cita in frases_cifra + [p[3] for p in plazos if p[0] == codigo]:
            if cita not in texto:
                raise SystemExit(f'La cita {cita!r} no está en la propuesta {codigo}')
        if codigo in deroga and not re.search(r'[Dd]erog', texto):
            raise SystemExit(f'La propuesta {codigo} no dice «derog»')
        completo = f'{titulo} {texto}'
        seccion = nuevo_apartado[clave]
        medidas.append({
            'n': numero[codigo],
            'bloque': int(seccion.split('.')[0]),
            'seccion': seccion,
            'pagina': pagina,
            'subapartado': None,
            'titulo': titulo,
            'tituloFrase': titulo,
            'texto': texto,
            'oculta': False,
            'categoria': categoria,
            'colectivos': coincidencias(completo, COLECTIVOS),
            'palancas': coincidencias(completo, EXTRA_PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': list(dict.fromkeys(frases_cifra)),
            'plazo': plazo,
            'deroga': deroga.get(codigo),
        })

    secciones = []
    for a in apartados:
        clave = f'{a.bloque}.{a.numero}'
        if clave not in nuevo_apartado:
            continue
        intro = []
        for k, (_, texto) in enumerate(a.parrafos, start=1):
            if f'{clave}.{k}' in medidas_tabla:
                break
            intro.append(texto)
        titulo = titulos_apartado.get(clave) or a.titulo or bloques_info[a.bloque - 1]['titulo']
        secciones.append({'id': nuevo_apartado[clave], 'bloque': nuevo_bloque[a.bloque], 'titulo': titulo,
                          'tituloFrase': titulo, 'intro': '\n\n'.join(intro), 'pagina': a.pagina, 'subapartados': []})
    bloques = []
    for b in bloques_usados:
        info = dict(bloques_info[b - 1])
        info['id'] = nuevo_bloque[b]
        info.setdefault('lema', '')
        info.setdefault('cita', '')
        info['intro'] = ''
        info['pagina'] = min(s['pagina'] for s in secciones if s['bloque'] == nuevo_bloque[b])
        bloques.append(info)
    for bloque in bloques:
        if not any(m['bloque'] == bloque['id'] for m in medidas):
            raise SystemExit(f'El bloque {bloque["id"]} no tiene propuestas')
    for seccion in secciones:
        if not any(m['seccion'] == seccion['id'] for m in medidas):
            raise SystemExit(f'El apartado {seccion["id"]} no tiene propuestas')

    programa = dict(cabecera)
    programa.update({
        'cifras': [{'valor': v, 'unidad': u, 'texto': t, 'contexto': cita, 'medida': numero[c]} for c, v, u, t, cita in cifras],
        'plazos': [{'plazo': p, 'texto': t, 'medida': numero[c]} for c, p, t, _ in plazos],
        'ordenPlazos': orden_plazos,
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    })
    return programa, orden


def escribir(programa: dict, orden: list[str], out: Path, depurar: Path | None) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(programa, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f"{programa['siglas']} {programa['elecciones']}: {len(programa['medidas'])} propuestas, "
          f"{len(programa['bloques'])} bloques, {len(programa['secciones'])} apartados -> {out}")
    if depurar:
        with open(depurar, 'w', encoding='utf-8') as f:
            for m in programa['medidas']:
                f.write(f"#{m['n']} [{orden[m['n'] - 1]}] {m['seccion']} p.{m['pagina']} {m['categoria']} | {m['titulo']}\n"
                        f"  colectivos={m['colectivos']} palancas={m['palancas']} territorios={m['territorios']}\n"
                        f"  cifras={m['cifras']} plazo={m['plazo']} deroga={m['deroga']}\n{m['texto']}\n\n")
