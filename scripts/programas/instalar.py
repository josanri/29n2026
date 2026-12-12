"""Instala un programa extraído: copia (u optimiza) el PDF, escribe el JSON y apunta el extractor en el manifiesto.

Uso: python scripts/programas/instalar.py <elección> <id> <extractor.py> <pdf-origen> <nombre-pdf-publico>
Ejemplo: python scripts/programas/instalar.py repeticiones/2019/generales cc extract_cc_2019n.py cc.pdf cc-manifiesto-10n-2019.pdf
Si el PDF pesa más de 3 MB, se pasa por `optimize_pdf.py`. El extractor se ejecuta contra el PDF ya instalado.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def main():
    eleccion, ident, extractor, origen, nombre = sys.argv[1:6]
    destino = RAIZ / 'public' / eleccion / 'programas' / nombre
    destino.parent.mkdir(parents=True, exist_ok=True)
    antes = Path(origen).stat().st_size
    if antes > 3_000_000:
        subprocess.run([sys.executable, str(RAIZ / 'scripts/programas/optimize_pdf.py'), origen, str(destino)], check=True)
    else:
        shutil.copyfile(origen, destino)
    print(f'PDF: {antes / 1e6:.1f} MB -> {destino.stat().st_size / 1e6:.1f} MB')
    salida = RAIZ / 'src' / 'data' / eleccion / 'programas' / f'{ident}.json'
    subprocess.run([sys.executable, str(RAIZ / 'scripts/programas' / extractor), str(destino), str(salida)], check=True,
                   cwd=RAIZ / 'scripts/programas')
    manifiesto = RAIZ / 'scripts' / 'data' / f'{eleccion}.json'
    manifiesto.parent.mkdir(parents=True, exist_ok=True)
    datos = json.loads(manifiesto.read_text(encoding='utf-8')) if manifiesto.exists() else {}
    datos[ident] = {'script': f'programas/{extractor}', 'pdf': nombre}
    manifiesto.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
