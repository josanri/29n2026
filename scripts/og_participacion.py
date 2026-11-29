"""Dibuja las piezas para redes de la participación del día de las elecciones: imagen de X (1600 × 900), portada del
reel (1080 × 1920, PNG) y reel vertical (1080 × 1920, MP4 de unos 14 s, con un ritmo de fondo).

Estilo «Edición Tinta», el de las tarjetas de `scripts/og_sections.ts`: fondo negro, texto blanco, el amarillo de la
marca como único acento (bandas, reglas, etiquetas y las cifras que importan) y gris apagado para lo secundario. 2023
va en trama de puntos, como en la web (`--trama-*` en `src/styles/tokens.css`). Las cifras salen de
`public/2026/generales/resultados/datos/participacion.json`: España en cada avance y cada comunidad en el último.

Uso: python scripts/og_participacion.py [--sin-reel]
Salida: stories/participacion-<hora>-x.png, stories/participacion-<hora>-portada.png y
stories/participacion-<hora>-reel.mp4 (fuera de `public/`).
Requiere: playwright con chromium, `npm install` (las fuentes) y ffmpeg para el reel.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
FEED = RAIZ / 'public' / '2026' / 'generales' / 'resultados' / 'datos' / 'participacion.json'
SALIDA = RAIZ / 'stories'
FUENTES = RAIZ / 'node_modules'
URL = 'electosfera.es/2026/generales/resultados'
FPS = 30
REEL_SEGUNDOS = 14
BPM = 120
# El fondo del reel, hecho aquí (sin música de nadie): un bombo en cada tiempo, que baja de 150 a 50 Hz, y un charles
# de ruido entre tiempo y tiempo. Entra en 0,3 s y se apaga en los últimos 1,5 s.
_B = 60 / BPM
_T = f'mod(t,{_B})'
_H = f'mod(t+{_B / 2},{_B})'
SONIDO = (
    f"aevalsrc='0.55*sin(2*PI*(50*{_T}+100*(1-exp(-30*{_T}))/30))*exp(-9*{_T})"
    f"+0.10*(2*random(0)-1)*exp(-70*{_H})':s=44100:d={REEL_SEGUNDOS},"
    f"afade=t=in:d=0.3,afade=t=out:st={REEL_SEGUNDOS - 1.5}:d=1.5"
)
# Los colores de las tarjetas de `og_sections.ts`.
AMARILLO = '#ffd23f'
BLANCO = '#ffffff'
NEGRO = '#000000'
APAGADO = '#c8c8c8'
SUTIL = '#3a3a3a'


def fuente(familia, archivo, peso):
    return f"@font-face{{font-family:{familia};src:url({(FUENTES / archivo).as_uri()}) format('woff2');font-weight:{peso};}}"


CSS_FUENTES = ''.join([
    fuente('Archivo', '@fontsource-variable/archivo/files/archivo-latin-ext-wght-normal.woff2', '100 900'),
    fuente('Archivo', '@fontsource-variable/archivo/files/archivo-latin-wght-normal.woff2', '100 900'),
    fuente('BSD', '@fontsource/big-shoulders-display/files/big-shoulders-display-latin-ext-900-normal.woff2', 900),
    fuente('BSD', '@fontsource/big-shoulders-display/files/big-shoulders-display-latin-900-normal.woff2', 900),
])


def pct(valor):
    return f'{valor:.2f}'.replace('.', ',') + ' %'


def puntos(valor):
    return ('+' if valor >= 0 else '−') + f'{abs(valor):.2f}'.replace('.', ',')


def datos():
    feed = json.loads(FEED.read_text(encoding='utf-8'))
    avances = [u for u in feed['national']['updates'] if u['turnout'] is not None]
    if not avances:
        raise SystemExit('participacion.json: todavía no hay ningún avance')
    ultimo = avances[-1]
    orden = ultimo['order'] - 1
    comunidades = []
    for c in feed['communities']:
        u = c['updates'][orden]
        if u['turnout'] is None:
            continue
        previo = u['previous']['turnout'] if u['previous'] else None
        comunidades.append({'n': c['name'], 'v': u['turnout'], 'p': previo})
    comunidades.sort(key=lambda c: -c['v'])
    return {'avances': avances, 'ultimo': ultimo, 'previo': feed['previousLabel'], 'comunidades': comunidades}


def pagina(d, formato):
    """HTML de una pieza. `window.pintar(t)` deja la pieza en el instante t (0..1); 1 es la imagen fija."""
    ultimo, previo = d['ultimo'], d['previo']
    cambio = ultimo['turnout'] - ultimo['previous']['turnout']
    ancho = formato == 'x'
    m = {
        'x': dict(w=1600, h=900, banda=14, pad='30px 64px 24px', wm=50, badge=25, titulo=104, hero=210, txt=25,
                  stat=30, com=21, fila=27.5, bar=8, nota=17, pie=24),
        'reel': dict(w=1080, h=1920, banda=18, pad='60px 60px 40px', wm=58, badge=30, titulo=150, hero=230, txt=31,
                     stat=38, com=25, fila=31, bar=10, nota=21, pie=28),
    }[formato]
    stats = ''.join(
        f'''<span class="stat"><b class="cuenta" data-v="{u['turnout']}">{pct(u['turnout'])}</b> a las {u['time']}</span>
            <span class="stat"><b>{puntos(u['turnout'] - u['previous']['turnout'])}</b> sobre {previo}</span>'''
        for u in d['avances'][:-1])
    filas = ''.join(
        f'''<div class="com"><span class="com__n">{c['n']}</span>
              <span class="com__barras"><span class="b b--hoy" style="--w:{c['v']}%"></span>
                <span class="b b--antes" style="--w:{c['p'] or 0}%"></span></span>
              <span class="com__v">{pct(c['v']).replace(' %', '')}</span>
              <span class="com__d">{puntos(c['v'] - c['p']) if c['p'] is not None else ''}</span></div>'''
        for c in d['comunidades'])
    trama = f'radial-gradient({APAGADO} 1.3px, transparent 1.7px) 0 0 / 5px 5px'
    return f"""<!doctype html><html lang="es"><meta charset="utf-8"><style>{CSS_FUENTES}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ width: {m['w']}px; height: {m['h']}px; font-family: Archivo, sans-serif; color: {BLANCO}; background: {NEGRO};
        border-top: {m['banda']}px solid {AMARILLO}; border-bottom: {m['banda'] // 2}px solid {AMARILLO}; overflow: hidden; }}
.card {{ height: 100%; display: flex; flex-direction: column; padding: {m['pad']}; }}
.cuerpo {{ display: {'grid' if ancho else 'block'}; grid-template-columns: 1fr 1.08fr; gap: 0 64px; align-items: start; }}
.cab {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 18px; border-bottom: 3px solid {AMARILLO}; }}
.wm {{ display: flex; align-items: center; font: 900 {m['wm']}px/1 BSD; letter-spacing: .01em; }}
.dot {{ width: .675em; height: .675em; margin: 0 .075em; border: .07em solid {BLANCO}; border-radius: 50%; background: {AMARILLO}; }}
.badge {{ padding: 6px 14px; background: {AMARILLO}; color: {NEGRO}; font: 800 {m['badge']}px/1.15 Archivo; white-space: nowrap; }}
.titulo {{ font: 900 {m['titulo']}px/.92 BSD; margin-top: 22px; }}
.titulo span {{ display: {'block' if ancho else 'none'}; color: {AMARILLO}; }}
.hero {{ margin-top: 18px; padding-bottom: .1em; font: 900 {m['hero']}px/.86 BSD; color: {AMARILLO}; font-variant-numeric: tabular-nums; }}
.hero small {{ font-size: .42em; }}
.hero-txt {{ font: 700 {m['txt']}px/1.25 Archivo; margin-top: 4px; }}
.hero-txt b {{ color: {AMARILLO}; font-weight: 800; }}
.stats {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 30px; margin-top: 18px; padding-top: 16px;
          border-top: 3px solid {SUTIL}; font: 500 {m['txt'] * .9}px/1.2 Archivo; color: {APAGADO}; }}
.stats b {{ font: 800 {m['stat']}px/1 Archivo; color: {AMARILLO}; }}
.leyenda {{ display: flex; gap: 28px; font: 600 {m['com']}px Archivo; color: {APAGADO}; margin: 20px 0 {'0' if ancho else '24px'}; }}
.leyenda span {{ display: inline-flex; align-items: center; gap: 10px; }}
.leyenda i {{ width: 36px; height: {m['bar'] * 1.5}px; background: {AMARILLO}; }}
.leyenda i.antes {{ height: {m['bar']}px; background: {trama}; }}
.coms-t {{ font: 900 {m['stat'] * 1.15}px/1 BSD; margin-bottom: 8px; {'' if ancho else f'padding-top: 20px; border-top: 3px solid {AMARILLO};'} }}
.coms-t span {{ color: {AMARILLO}; }}
.com {{ display: grid; grid-template-columns: {m['com'] * 11.2}px 1fr {m['com'] * 3.5}px {m['com'] * 3.5}px; gap: 14px;
        align-items: center; height: {m['fila']}px; border-bottom: 2px solid {SUTIL}; font: 700 {m['com']}px/1 Archivo; }}
.com__barras {{ display: grid; gap: 3px; }}
.b {{ display: block; height: {m['bar']}px; width: calc(var(--w) * var(--k, 1)); background: {AMARILLO}; }}
.b--antes {{ height: {round(m['bar'] * .8)}px; background: {trama}; }}
.com__v {{ text-align: right; font-weight: 900; font-variant-numeric: tabular-nums; }}
.com__d {{ text-align: right; color: {APAGADO}; font-weight: 600; font-variant-numeric: tabular-nums; }}
.nota {{ margin-top: 12px; font: 500 {m['nota']}px/1.35 Archivo; color: {APAGADO}; }}
.cta {{ display: {'none' if ancho else 'block'}; margin-top: 20px; padding: 18px 22px; border: 3px solid {AMARILLO};
        font: 700 26px/1.25 Archivo; }}
.cta b {{ display: block; font: 900 52px/1 BSD; color: {AMARILLO}; margin-bottom: 8px; }}
.cta .badge {{ display: inline-block; margin-top: 14px; }}
.pie {{ margin-top: auto; display: {'flex' if ancho else 'none'}; justify-content: space-between; align-items: center;
        gap: 24px; padding-top: 18px; border-top: 4px solid {AMARILLO}; }}
.pie span:last-child {{ font: 800 {m['pie']}px Archivo; color: {APAGADO}; }}
</style><body><div class="card">
  <div class="cuerpo">
    <div class="cabeza">
      <div class="cab"><div class="wm">ELECT<span class="dot"></span>SFERA</div><span class="badge">29N · {ultimo['time']}</span></div>
      <div class="titulo">PARTICIPACIÓN<span>A LAS {ultimo['time']}</span></div>
      <div class="hero"><span class="cuenta" data-v="{ultimo['turnout']}">{pct(ultimo['turnout']).replace(' %', '')}</span><small> %</small></div>
      <p class="hero-txt"><b>{puntos(cambio)} puntos</b> sobre {previo} a la misma hora ({pct(ultimo['previous']['turnout'])})</p>
      <div class="stats">{stats}</div>
      <div class="leyenda"><span><i></i>29N</span><span><i class="antes"></i>{previo}, a la misma hora</span></div>
    </div>
    <div class="datos">
      <div class="coms-t">POR COMUNIDAD <span>· {ultimo['time']}</span></div>
      {filas}
      <p class="nota">Ministerio del Interior, 100 % de las mesas. Sin el voto desde el extranjero (CERA). Barras de 0&nbsp;a&nbsp;100&nbsp;%.</p>
      <div class="cta"><b>MIRA TU MUNICIPIO</b>La participación de cada provincia y de cada municipio. A las 20:00, los resultados en directo.<br><span class="badge">{URL}</span></div>
    </div>
  </div>
  <div class="pie"><span class="badge">{URL}</span><span>Ministerio del Interior</span></div>
</div>
<script>
const fmt = (v) => v.toLocaleString('es-ES', {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
const ease = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const show = (el, p, dy = 40) => {{ if (!el) return; el.style.opacity = ease(p); el.style.transform = `translateY(${{(1 - ease(p)) * dy}}px)`; }};
const grow = (root, p) => root.querySelectorAll('.b').forEach((b) => b.style.setProperty('--k', ease(p)));
// Reel: el título; la cifra de España cuenta hasta su valor; el avance anterior; las comunidades una a una; la llamada a la web.
window.pintar = (t) => {{
  show(document.querySelector('.cab'), t / 0.04, 0);
  show(document.querySelector('.titulo'), (t - 0.02) / 0.06);
  const hero = document.querySelector('.hero');
  show(hero, (t - 0.07) / 0.05);
  const n = hero.querySelector('.cuenta');
  n.textContent = fmt(Number(n.dataset.v) * ease((t - 0.07) / 0.16));
  show(document.querySelector('.hero-txt'), (t - 0.21) / 0.05);
  show(document.querySelector('.stats'), (t - 0.26) / 0.05);
  document.querySelectorAll('.stats .cuenta').forEach((c) => {{
    c.textContent = fmt(Number(c.dataset.v) * ease((t - 0.26) / 0.08)) + ' %';
  }});
  show(document.querySelector('.leyenda'), (t - 0.34) / 0.05, 0);
  show(document.querySelector('.coms-t'), (t - 0.38) / 0.05);
  document.querySelectorAll('.com').forEach((el, i) => {{
    const inicio = 0.42 + i * 0.016;
    show(el, (t - inicio) / 0.04, 20);
    grow(el, (t - inicio) / 0.08);
  }});
  show(document.querySelector('.nota'), (t - 0.78) / 0.05, 0);
  show(document.querySelector('.cta'), (t - 0.82) / 0.08);
}};
</script></body></html>"""


def renderizar(pagina_de, prefijo, con_reel=True):
    """Dibuja las tres piezas: `pagina_de(formato)` da el HTML de 'x' o de 'reel', con `window.pintar(t)`.
    Salida: stories/<prefijo>-x.png, stories/<prefijo>-portada.png y stories/<prefijo>-reel.mp4."""
    SALIDA.mkdir(exist_ok=True)
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        navegador = p.chromium.launch()
        piezas = [('x', 'x'), ('reel', 'portada')] + ([('reel', 'reel')] if con_reel else [])
        for formato, nombre in piezas:
            w, h = {'x': (1600, 900), 'reel': (1080, 1920)}[formato]
            hoja = navegador.new_page(viewport={'width': w, 'height': h})
            html = Path(tmp) / f'{nombre}.html'
            html.write_text(pagina_de(formato), encoding='utf-8')
            hoja.goto(html.as_uri())
            hoja.evaluate('document.fonts.ready')
            if nombre != 'reel':
                hoja.evaluate('window.pintar(1)')
                destino = SALIDA / f'{prefijo}-{nombre}.png'
                hoja.screenshot(path=str(destino))
            else:
                total = FPS * REEL_SEGUNDOS
                for i in range(total):
                    # La animación dura el 80 % del reel; el resto, la imagen final quieta para leerla.
                    hoja.evaluate(f'window.pintar({min(1, i / (total * 0.8))})')
                    hoja.screenshot(path=str(Path(tmp) / f'f{i:04d}.png'))
                destino = SALIDA / f'{prefijo}-reel.mp4'
                subprocess.run([
                    'ffmpeg', '-y', '-loglevel', 'error',
                    '-framerate', str(FPS), '-i', str(Path(tmp) / 'f%04d.png'),
                    '-f', 'lavfi', '-i', SONIDO,
                    '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
                    '-profile:v', 'main', '-level:v', '4.0', '-g', str(FPS * 2),
                    '-r', str(FPS), '-pix_fmt', 'yuv420p',
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-shortest',
                    '-movflags', '+faststart', str(destino),
                ], check=True)
            hoja.close()
            print(destino.relative_to(RAIZ))
        navegador.close()


def main():
    d = datos()
    hora = d['ultimo']['time'].replace(':', '')
    renderizar(lambda formato: pagina(d, formato), f'participacion-{hora}', '--sin-reel' not in sys.argv)


if __name__ == '__main__':
    main()
