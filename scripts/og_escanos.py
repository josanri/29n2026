"""Dibuja las piezas para redes de los escaños del Congreso durante el recuento: imagen de X (1600 × 900), portada del
reel (1080 × 1920, PNG) y reel vertical (1080 × 1920, MP4 de 14 s con el ritmo de fondo de `og_participacion.py`).

Estilo «Edición Tinta», como `og_participacion.py`. El hemiciclo y las muestras llevan el color real de cada partido
(`src/data/2026/generales/resultados.ts`), en el orden del hemiciclo de la web; los textos van en blanco. Las cifras
salen de `public/2026/generales/resultados/datos/espana.json`, el archivo que escribe `scripts/results_official.ts`:
la suma de las 52 circunscripciones, con los escaños de la fuente o, si no los da, los de D'Hondt.

Uso:
  python scripts/og_escanos.py              las piezas del escrutado de ahora
  python scripts/og_escanos.py --vigilar    mira el archivo cada minuto y hace las piezas al pasar el 25, 50, 75, 99 y
                                            100 % escrutado (si el recuento ya va por el 60 %, hace solo la del 50 %)
  --ensayo                                  acepta un archivo de ensayo (`kind: simulacion`), para probar
  --manual <archivo.txt>                    las cifras copiadas a mano de la web oficial (ver `datos_manual`), para
                                            cuando la API no responde
  --sin-reel                                solo las dos imágenes
Salida: stories/escanos-<escrutado>-x.png, -portada.png, -reel.mp4 y -textos.md (fuera de `public/`).
"""
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

from og_participacion import (AMARILLO, APAGADO, BLANCO, CSS_FUENTES, NEGRO, RAIZ, SALIDA, SUTIL, URL, renderizar)

ESPANA = RAIZ / 'public' / '2026' / 'generales' / 'resultados' / 'datos' / 'espana.json'
CATALOGO = RAIZ / 'src' / 'data' / '2026' / 'generales' / 'resultados.ts'
HECHOS = SALIDA / 'escanos-hechos.json'
HITOS = [25, 50, 75, 99, 100]
MAYORIA = 176
UMBRAL = 0.03


def catalogo():
    """Los partidos de `resultados.ts`, en su orden (el del hemiciclo): id → color, siglas y escaños de 2023."""
    texto = CATALOGO.read_text(encoding='utf-8')
    partidos = {}
    for m in re.finditer(r"\{ id: '([^']+)', acronym: '([^']+)', name: '[^']*', color: '(#[0-9a-fA-F]{6})', seats2023: (\d+)", texto):
        partidos[m.group(1)] = {'orden': len(partidos), 'siglas': m.group(2), 'color': m.group(3), 'antes': int(m.group(4))}
    otro = re.search(r"otherColor[^']*'(#[0-9a-fA-F]{6})'", texto)
    return partidos, (otro.group(1) if otro else '#7d7d7d')


def dhondt(votos, escanos, validos):
    """LOREG, art. 163: el 3 % de los votos válidos de la circunscripción y el reparto de D'Hondt."""
    listas = {i: v for i, v in votos.items() if v > 0 and v >= UMBRAL * validos}
    reparto = {i: 0 for i in votos}
    for _ in range(escanos if listas else 0):
        mejor = max(listas, key=lambda i: (listas[i] / (reparto[i] + 1), listas[i]))
        reparto[mejor] += 1
    return reparto


def datos(ensayo=False):
    feed = json.loads(ESPANA.read_text(encoding='utf-8'))
    if feed.get('kind') == 'simulacion' and not ensayo:
        raise SystemExit(f'{ESPANA.name} es de un ensayo (kind: simulacion). Usa --ensayo para probar con él.')
    partidos, otro = catalogo()
    total, peso, escanos_total, validos = {}, 0.0, 0, 0
    for area in feed['areas']:
        validos_area = sum(p['votes'] for p in area['parties']) + area['blank']
        validos += validos_area
        if all(isinstance(p.get('seats'), int) for p in area['parties']):
            reparto = {p['id']: p['seats'] for p in area['parties']}
        else:
            reparto = dhondt({p['id']: p['votes'] for p in area['parties']}, area['seats'], validos_area)
        peso += area['counted'] * area['seats']
        escanos_total += area['seats']
        for p in area['parties']:
            t = total.setdefault(p['id'], {'id': p['id'], 'siglas': p['acronym'], 'votos': 0, 'escanos': 0, 'color': p.get('color')})
            t['votos'] += p['votes']
            t['escanos'] += reparto.get(p['id'], 0)
    lista = []
    for t in total.values():
        c = partidos.get(t['id'])
        t['color'] = c['color'] if c else (t['color'] or otro)
        t['siglas'] = c['siglas'] if c else t['siglas']
        t['antes'] = c['antes'] if c else None
        t['orden'] = c['orden'] if c else 999
        t['pct'] = 100 * t['votos'] / validos if validos else 0
        lista.append(t)
    con_escano = sorted([t for t in lista if t['escanos'] > 0], key=lambda t: (-t['escanos'], -t['votos']))
    # Las circunscripciones sin votos contados (Canarias empieza una hora después): sus escaños van en gris.
    pendientes = [a for a in feed['areas'] if a['seats'] and not a['counted']]
    return {
        'pendientes': pendientes,
        # El escrutado oficial de España (mesas), si el archivo lo tiene; si no, la media de las provincias por escaños.
        'escrutado': feed['counted'] if isinstance(feed.get('counted'), (int, float)) else (peso / escanos_total if escanos_total else 0),
        'hora': datetime.fromisoformat(feed['updatedAt'].replace('Z', '+00:00')).astimezone().strftime('%H:%M'),
        'partidos': con_escano,
        'hemiciclo': sorted(con_escano, key=lambda t: (t['orden'], -t['escanos'])),
        'asignados': sum(t['escanos'] for t in con_escano),
        'ensayo': feed.get('kind') == 'simulacion',
    }


def datos_manual(ruta):
    """Las cifras copiadas a mano de la web oficial, para cuando la API no responde. Formato de texto:
         escrutado 50,12
         hora 21:15            (opcional; si falta, la hora de ahora)
         PP 145 38,2           (siglas, escaños y, si se quiere, el % de voto)
         PSOE 120 33,1
       Las siglas se buscan en el catálogo de `resultados.ts` (siglas y alias) para el color y los escaños de 2023."""
    texto = CATALOGO.read_text(encoding='utf-8')
    partidos, otro = catalogo()
    alias = {}
    for m in re.finditer(r"\{ id: '([^']+)', acronym: '([^']+)'.*?aliases: \[([^\]]*)\]", texto):
        for nombre in [m.group(2), *re.findall(r"'([^']+)'", m.group(3))]:
            alias.setdefault(nombre.upper(), m.group(1))
    escrutado, hora, lista = None, time.strftime('%H:%M'), []
    for linea in Path(ruta).read_text(encoding='utf-8').splitlines():
        partes = linea.split()
        if not partes or partes[0].startswith('#'):
            continue
        if partes[0].lower() == 'escrutado':
            escrutado = float(partes[1].replace(',', '.').rstrip('%'))
            continue
        if partes[0].lower() == 'hora':
            hora = partes[1]
            continue
        # Las siglas pueden tener espacios («EH Bildu»): los números van al final.
        numeros = [x for x in partes if re.fullmatch(r'\d+([.,]\d+)?%?', x)]
        siglas = ' '.join(partes[:len(partes) - len(numeros)])
        if not siglas or not numeros:
            raise SystemExit(f'{ruta}: no entiendo la línea «{linea}»')
        pid = alias.get(siglas.upper())
        c = partidos.get(pid) if pid else None
        lista.append({
            'id': pid or siglas, 'siglas': c['siglas'] if c else siglas, 'escanos': int(numeros[0]),
            'pct': float(numeros[1].replace(',', '.').rstrip('%')) if len(numeros) > 1 else None,
            'color': c['color'] if c else otro, 'antes': c['antes'] if c else None, 'orden': c['orden'] if c else 999,
        })
    if escrutado is None:
        raise SystemExit(f'{ruta}: falta la línea «escrutado 50,12»')
    con_escano = sorted([t for t in lista if t['escanos'] > 0], key=lambda t: -t['escanos'])
    return {
        'escrutado': escrutado, 'hora': hora, 'partidos': con_escano,
        'hemiciclo': sorted(con_escano, key=lambda t: (t['orden'], -t['escanos'])),
        'asignados': sum(t['escanos'] for t in con_escano), 'ensayo': False,
    }


def num(valor, dec=2):
    return f'{valor:.{dec}f}'.replace('.', ',')


def dif(t):
    if t['antes'] is None:
        return 'nuevo' if t['escanos'] else ''
    d = t['escanos'] - t['antes']
    return '=' if d == 0 else ('+' if d > 0 else '−') + str(abs(d))


def pagina(d, formato):
    """HTML de una pieza. `window.pintar(t)` deja la pieza en el instante t (0..1); 1 es la imagen fija."""
    ancho = formato == 'x'
    m = {
        'x': dict(w=1600, h=900, banda=14, pad='30px 64px 24px', wm=50, badge=25, titulo=96, hemi=600, fila=44,
                  sig=26, esc=40, txt=21, nota=17, pie=24, max=11),
        'reel': dict(w=1080, h=1920, banda=18, pad='60px 60px 40px', wm=58, badge=30, titulo=140, hemi=820, fila=46,
                     sig=29, esc=44, txt=23, nota=21, pie=28, max=10),
    }[formato]
    escrutado = num(d['escrutado'])
    pend = d.get('pendientes') or []
    nombres = [f"{a['name']} ({a['seats']})" for a in pend]
    gris = (f" En gris, {sum(a['seats'] for a in pend)} escaños sin escrutar todavía: "
            + (', '.join(nombres[:-1]) + ' y ' + nombres[-1] if len(nombres) > 1 else nombres[0]) + '.') if pend else ''
    # «Otros» junta dos partidos o más; si solo sobra uno, va con su nombre.
    corte = m['max'] + 1 if len(d['partidos']) == m['max'] + 1 else m['max']
    visibles = d['partidos'][:corte]
    resto = d['partidos'][corte:]
    filas = ''.join(
        f'''<div class="fila"><i style="background:{t['color']}"></i><span class="sig">{t['siglas']}</span>
              <span class="barra"><span class="b" style="--w:{100 * t['escanos'] / MAYORIA:.2f}%;background:{t['color']}"></span></span>
              <b class="esc cuenta" data-v="{t['escanos']}">{t['escanos']}</b>
              <span class="dif">{dif(t)}</span><span class="pct">{num(t['pct'], 1) + ' %' if t['pct'] is not None else ''}</span></div>'''
        for t in visibles)
    if resto:
        filas += f'''<div class="fila fila--resto"><i></i><span class="sig">Otros {len(resto)}</span><span class="barra"></span>
              <b class="esc">{sum(t['escanos'] for t in resto)}</b><span class="dif"></span><span class="pct"></span></div>'''
    # Los escaños de las circunscripciones sin escrutar, al final y en el gris de `--color-pending` (tema oscuro).
    asientos = json.dumps([[t['color'], t['escanos']] for t in d['hemiciclo']]
                          + ([['#5c5c5c', sum(a['seats'] for a in pend)]] if pend else []))
    ensayo = '<span class="ensayo">ENSAYO · DATOS FALSOS</span>' if d['ensayo'] else ''
    return f"""<!doctype html><html lang="es"><meta charset="utf-8"><style>{CSS_FUENTES}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ width: {m['w']}px; height: {m['h']}px; font-family: Archivo, sans-serif; color: {BLANCO}; background: {NEGRO};
        border-top: {m['banda']}px solid {AMARILLO}; border-bottom: {m['banda'] // 2}px solid {AMARILLO}; overflow: hidden; }}
.card {{ height: 100%; display: flex; flex-direction: column; padding: {m['pad']}; }}
.cuerpo {{ display: {'grid' if ancho else 'block'}; grid-template-columns: 1fr 1fr; gap: 0 64px; align-items: start; }}
.cab {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 18px; border-bottom: 3px solid {AMARILLO}; }}
.wm {{ display: flex; align-items: center; font: 900 {m['wm']}px/1 BSD; letter-spacing: .01em; }}
.dot {{ width: .675em; height: .675em; margin: 0 .075em; border: .07em solid {BLANCO}; border-radius: 50%; background: {AMARILLO}; }}
.badge {{ padding: 6px 14px; background: {AMARILLO}; color: {NEGRO}; font: 800 {m['badge']}px/1.15 Archivo; white-space: nowrap; }}
.titulo {{ font: 900 {m['titulo']}px/.92 BSD; margin-top: 22px; }}
.titulo span {{ display: block; color: {AMARILLO}; font-size: .62em; margin-top: 8px; }}
.ensayo {{ display: inline-block; margin-top: 12px; padding: 4px 12px; border: 3px solid {AMARILLO}; color: {AMARILLO}; font: 800 {m['txt']}px Archivo; }}
.hemi {{ position: relative; width: {m['hemi']}px; max-width: 100%; margin: {'22px' if ancho else '26px'} auto 0; }}
.hemi svg {{ display: block; width: 100%; height: auto; }}
.hemi__c {{ position: absolute; left: 0; right: 0; bottom: 0; text-align: center; }}
.hemi__n {{ font: 900 {m['esc'] * 2}px/.9 BSD; }}
.hemi__t {{ font: 600 {m['txt'] * (.8 if ancho else 1)}px/1.2 Archivo; color: {APAGADO}; }}
.tabla-t {{ display: flex; justify-content: space-between; font: 600 {m['txt'] * .9}px Archivo; color: {APAGADO};
            padding: {'0' if ancho else '22px'} 0 8px; {'' if ancho else f'margin-top: 26px; border-top: 3px solid {AMARILLO};'} }}
.fila {{ display: grid; grid-template-columns: {m['sig'] * .75}px {m['sig'] * 6.3}px 1fr {m['esc'] * 1.6}px {m['sig'] * 2.2}px {m['sig'] * 2.9}px;
         gap: 14px; align-items: center; height: {m['fila']}px; border-bottom: 2px solid {SUTIL}; }}
.fila i {{ width: {m['sig'] * .75}px; height: {m['sig'] * .75}px; border: 2px solid {BLANCO}; }}
.fila--resto i {{ border-color: {APAGADO}; }}
.sig {{ font: 800 {m['sig']}px/1 Archivo; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.barra {{ position: relative; height: {m['fila'] * .32}px; }}
.barra::after {{ content: ''; position: absolute; top: -6px; bottom: -6px; right: 0; border-right: 2px dashed {APAGADO}; }}
.fila--resto .barra::after {{ display: none; }}
.b {{ display: block; height: 100%; width: calc(min(var(--w), 100%) * var(--k, 1)); }}
.esc {{ text-align: right; font: 900 {m['esc']}px/1 BSD; font-variant-numeric: tabular-nums; }}
.dif {{ text-align: right; font: 700 {m['txt']}px Archivo; color: {APAGADO}; font-variant-numeric: tabular-nums; }}
.pct {{ text-align: right; font: 600 {m['txt']}px Archivo; color: {APAGADO}; font-variant-numeric: tabular-nums; }}
.nota {{ margin-top: 12px; font: 500 {m['nota']}px/1.35 Archivo; color: {APAGADO}; }}
.cta {{ display: {'none' if ancho else 'block'}; margin-top: 22px; padding: 18px 22px; border: 3px solid {AMARILLO};
        font: 700 26px/1.25 Archivo; }}
.cta b {{ display: block; font: 900 52px/1 BSD; color: {AMARILLO}; margin-bottom: 8px; }}
.cta .badge {{ display: inline-block; margin-top: 14px; }}
.pie {{ margin-top: auto; display: {'flex' if ancho else 'none'}; justify-content: space-between; align-items: center;
        gap: 24px; padding-top: 18px; border-top: 4px solid {AMARILLO}; }}
.pie span:last-child {{ font: 800 {m['pie']}px Archivo; color: {APAGADO}; }}
</style><body><div class="card">
  <div class="cuerpo">
    <div class="cabeza">
      <div class="cab"><div class="wm">ELECT<span class="dot"></span>SFERA</div><span class="badge">29N · {d['hora']}</span></div>
      <div class="titulo">CONGRESO<span>ESCRUTADO EL {escrutado} %</span></div>
      {ensayo}
      <div class="hemi"><svg id="hemi" viewBox="0 0 1000 520"></svg>
        <div class="hemi__c"><div class="hemi__n">{MAYORIA}</div><div class="hemi__t">escaños para la mayoría</div></div></div>
    </div>
    <div class="datos">
      <div class="tabla-t"><span>Escaños · diferencia con 2023 · % de voto</span><span>- - - {MAYORIA}</span></div>
      {filas}
      <p class="nota">Resultados provisionales del Ministerio del Interior con el {escrutado} % escrutado. Los escaños pueden cambiar hasta el final del recuento.{gris}</p>
      <div class="cta"><b>SIGUE EL RECUENTO</b>Congreso y Senado, provincia a provincia y municipio a municipio.<br><span class="badge">{URL}</span></div>
    </div>
  </div>
  <div class="pie"><span class="badge">{URL}</span><span>Ministerio del Interior</span></div>
</div>
<script>
// Hemiciclo de 350 escaños en 10 filas: cada fila con escaños según su radio; de izquierda a derecha, por partido.
const svg = document.getElementById('hemi');
const FILAS = 10, TOTAL = 350, R0 = 0.42, CX = 500, CY = 505, RMAX = 490;
const radios = Array.from({{ length: FILAS }}, (_, i) => R0 + (1 - R0) * i / (FILAS - 1));
const suma = radios.reduce((a, b) => a + b, 0);
let cuotas = radios.map((r) => TOTAL * r / suma);
let enteros = cuotas.map(Math.floor);
let falta = TOTAL - enteros.reduce((a, b) => a + b, 0);
cuotas.map((c, i) => [c - enteros[i], i]).sort((a, b) => b[0] - a[0]).slice(0, falta).forEach(([, i]) => enteros[i]++);
const puntos = [];
radios.forEach((r, i) => {{
  const n = enteros[i];
  for (let j = 0; j < n; j++) {{
    const a = Math.PI * (1 - j / (n - 1));
    puntos.push({{ a, x: CX + Math.cos(a) * r * RMAX, y: CY - Math.sin(a) * r * RMAX }});
  }}
}});
puntos.sort((p, q) => q.a - p.a);
const radio = RMAX * (1 - R0) / FILAS * 0.36;
const colores = [];
for (const [color, n] of {asientos}) for (let k = 0; k < n; k++) colores.push(color);
const circulos = puntos.map((p, i) => {{
  const c = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
  c.setAttribute('cx', p.x.toFixed(1)); c.setAttribute('cy', p.y.toFixed(1)); c.setAttribute('r', radio.toFixed(1));
  svg.appendChild(c);
  return c;
}});
const fmt = (v) => String(Math.round(v));
const ease = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const show = (el, p, dy = 40) => {{ if (!el) return; el.style.opacity = ease(p); el.style.transform = `translateY(${{(1 - ease(p)) * dy}}px)`; }};
// Reel: el título; el hemiciclo se llena de izquierda a derecha; los partidos uno a uno; la llamada a la web.
window.pintar = (t) => {{
  show(document.querySelector('.cab'), t / 0.04, 0);
  show(document.querySelector('.titulo'), (t - 0.02) / 0.06);
  show(document.querySelector('.ensayo'), (t - 0.05) / 0.05, 0);
  const llenos = Math.round(colores.length * ease((t - 0.08) / 0.3));
  circulos.forEach((c, i) => c.setAttribute('fill', i < llenos ? colores[i] : '{SUTIL}'));
  show(document.querySelector('.hemi__c'), (t - 0.3) / 0.06, 20);
  show(document.querySelector('.tabla-t'), (t - 0.36) / 0.05, 0);
  document.querySelectorAll('.fila').forEach((el, i) => {{
    const inicio = 0.4 + i * 0.03;
    show(el, (t - inicio) / 0.05, 20);
    el.querySelectorAll('.b').forEach((b) => b.style.setProperty('--k', ease((t - inicio) / 0.1)));
    el.querySelectorAll('.cuenta').forEach((c) => {{ c.textContent = fmt(Number(c.dataset.v) * ease((t - inicio) / 0.1)); }});
  }});
  show(document.querySelector('.nota'), (t - 0.78) / 0.05, 0);
  show(document.querySelector('.cta'), (t - 0.82) / 0.08);
}};
</script></body></html>"""


def textos(d):
    """El texto de Instagram y el de X, con los partidos con escaño."""
    e = num(d['escrutado'])
    lineas = '\n'.join(f"▪️ {t['siglas']}: {t['escanos']} ({dif(t)})" for t in d['partidos'][:8])
    corto = ' · '.join(f"{t['siglas']} {t['escanos']}" for t in d['partidos'][:6])
    return f"""# Escaños con el {e} % escrutado · textos para redes

## Instagram (reel: -reel.mp4, portada: -portada.png)

🗳️ Congreso con el {e} % escrutado

{lineas}

Entre paréntesis, la diferencia con 2023. La mayoría absoluta son {MAYORIA} escaños. Son datos provisionales: los escaños pueden cambiar hasta el final del recuento.

👉 Congreso y Senado, provincia a provincia y municipio a municipio, en {URL} (enlace en la bio).

Datos: Ministerio del Interior.

#29N #EleccionesGenerales #Elecciones2026 #Resultados #Electosfera

## X (imagen: -x.png)

🗳️ Congreso con el {e} % escrutado:

{corto}

Mayoría: {MAYORIA}. Datos provisionales del Ministerio del Interior.

Provincia a provincia y municipio a municipio:
{URL}

#29N
"""


def piezas(d, prefijo, con_reel):
    renderizar(lambda formato: pagina(d, formato), prefijo, con_reel)
    destino = SALIDA / f'{prefijo}-textos.md'
    destino.write_text(textos(d), encoding='utf-8')
    print(destino.relative_to(RAIZ))


def vigilar(ensayo, con_reel):
    hechos = set(json.loads(HECHOS.read_text(encoding='utf-8'))) if HECHOS.exists() else set()
    print(f'Vigilo {ESPANA.relative_to(RAIZ)} cada minuto. Hitos: {HITOS}. Hechos: {sorted(hechos) or "ninguno"}.')
    while len(hechos) < len(HITOS):
        try:
            d = datos(ensayo)
            pasados = [h for h in HITOS if d['escrutado'] >= h]
            nuevo = pasados[-1] if pasados else None
            if nuevo is not None and nuevo not in hechos:
                print(f"{time.strftime('%H:%M:%S')} · {num(d['escrutado'])} % escrutado: piezas del {nuevo} %")
                piezas(d, f'escanos-{nuevo}', con_reel)
                # Un hito que el recuento ya pasó no se hace después: solo el último.
                hechos.update(h for h in HITOS if h <= nuevo)
                HECHOS.write_text(json.dumps(sorted(hechos)), encoding='utf-8')
        except (FileNotFoundError, json.JSONDecodeError, KeyError) as error:
            print(f"{time.strftime('%H:%M:%S')} · sin datos todavía ({error.__class__.__name__})")
        except SystemExit as aviso:
            print(f"{time.strftime('%H:%M:%S')} · {aviso}")
        time.sleep(60)


def main():
    ensayo = '--ensayo' in sys.argv
    con_reel = '--sin-reel' not in sys.argv
    if '--vigilar' in sys.argv:
        vigilar(ensayo, con_reel)
        return
    if '--manual' in sys.argv:
        d = datos_manual(sys.argv[sys.argv.index('--manual') + 1])
        piezas(d, f"escanos-{round(d['escrutado'])}", con_reel)
        return
    d = datos(ensayo)
    piezas(d, f"escanos-{round(d['escrutado'])}{'-ensayo' if ensayo else ''}", con_reel)


if __name__ == '__main__':
    main()
