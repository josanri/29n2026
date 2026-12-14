"""Reserva de trabajo para varios agentes que comparten el mismo árbol de trabajo.

Uso (desde la raíz del repositorio):
    python scripts/programas/claim.py list
    python scripts/programas/claim.py take <id> <agente> [nota]
    python scripts/programas/claim.py release <id> <agente> [--force]
    python scripts/programas/claim.py lock-build <agente>
    python scripts/programas/claim.py unlock-build <agente> [--force]

`release` y `unlock-build` solo borran la reserva si el agente es su dueño. Con `--force` se borra aunque sea de otro
(solo si la reserva quedó colgada). Sin agente se borra sin comprobar, como antes, y avisa: pasa siempre tu nombre.
`lock-build` caduca a los 30 minutos (una compilación tarda unos 4); las demás reservas, a las 6 horas.

Cada reserva es un archivo en .claims/<id>.json. Se crea con O_EXCL: si dos agentes
reservan el mismo id a la vez, solo uno lo consigue. La carpeta .claims/ no se versiona.
"""

import json
import os
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CARPETA = RAIZ / ".claims"
CADUCA_HORAS = 6
CADUCA_COMPILACION_MIN = 30


def ruta(id_):
    if not id_ or any(c in id_ for c in "/\\ "):
        sys.exit("El id no puede tener espacios ni barras: usa <eleccion>-<partido>, por ejemplo 2019-municipales-compromis-betera")
    return CARPETA / f"{id_}.json"


def leer(p):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def caducada(datos, id_=""):
    limite = CADUCA_COMPILACION_MIN * 60 if id_ == "_build" else CADUCA_HORAS * 3600
    return time.time() - datos.get("hora", 0) > limite


def tomar(id_, agente, nota=""):
    CARPETA.mkdir(exist_ok=True)
    p = ruta(id_)
    if p.exists() and caducada(leer(p), id_):
        print(f"La reserva de {id_} caducó; se reemplaza.")
        p.unlink()
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        d = leer(p)
        sys.exit(f"OCUPADO: {id_} lo tiene {d.get('agente', '?')} ({d.get('nota', '')}). Elige otro.")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump({"agente": agente, "nota": nota, "hora": time.time()}, f, ensure_ascii=False)
    print(f"OK: {id_} reservado para {agente}.")


def soltar(id_, agente, force):
    """Borra una reserva. Solo su dueño puede, salvo --force o que haya caducado."""
    p = ruta(id_)
    if not p.exists():
        print(f"{id_} no estaba reservado.")
        return
    datos = leer(p)
    dueno = datos.get("agente", "?")
    if agente is None:
        print(f"AVISO: sin agente no se comprueba el dueño ({id_} era de {dueno}). Pasa tu nombre.")
    elif dueno != agente and not force and not caducada(datos, id_):
        sys.exit(f"NO ES TUYA: {id_} es de {dueno}, no de {agente}. No se borra. Usa --force solo si quedó colgada.")
    p.unlink(missing_ok=True)
    print(f"Liberado {id_}.")


def main(argv):
    force = "--force" in argv
    argv = [a for a in argv if a != "--force"]
    if len(argv) < 2:
        sys.exit(__doc__)
    orden = argv[1]
    if orden == "list":
        if not CARPETA.exists() or not any(CARPETA.glob("*.json")):
            print("Sin reservas.")
        for p in sorted(CARPETA.glob("*.json")) if CARPETA.exists() else []:
            d = leer(p)
            edad = int((time.time() - d.get("hora", 0)) / 60)
            marca = " (caducada)" if caducada(d, p.stem) else ""
            print(f"{p.stem}: {d.get('agente', '?')}, hace {edad} min{marca} {d.get('nota', '')}")
    elif orden == "take" and len(argv) >= 4:
        tomar(argv[2], argv[3], " ".join(argv[4:]))
    elif orden == "release" and len(argv) >= 3:
        soltar(argv[2], argv[3] if len(argv) >= 4 else None, force)
    elif orden == "lock-build" and len(argv) >= 3:
        tomar("_build", argv[2], "compilación en curso")
    elif orden == "unlock-build":
        soltar("_build", argv[2] if len(argv) >= 3 else None, force)
    else:
        sys.exit(__doc__)


main(sys.argv)
