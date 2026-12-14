"""Dibuja las piezas para redes de tres novedades del archivo de Electosfera:
  1. `legislaturas`: las 15 legislaturas del Congreso (I–XV, 1979–2026) y sus votaciones.
  2. `ruiz-mateos-1994`: programa de la Agrupación Ruiz-Mateos (Europeas 1994), cortesía de la Biblioteca del Senado.
  3. `pce-1979`: programa del PCE (Generales 1979), cortesía del Archivo Histórico del PCE.
  4. `pce-1982`: programa del PCE (Generales 1982), cortesía del Archivo Histórico de CCOO de Andalucía.
  5. `archivo-programas`: resumen de los programas nuevos del commit `ARCHIVO_COMMIT` (autonómicas, municipales, europeas).

Para cada pieza genera:
  - stories/<slug>-x.png        imagen horizontal para X / Twitter (1600 × 900)
  - stories/<slug>-portada.png  portada vertical para Instagram (1080 × 1920)
  - stories/<slug>-reel.mp4     reel vertical animado con ritmo de fondo (1080 × 1920, 14 s)
  - stories/<slug>-textos.md    textos listos para publicar en Instagram y X

Estilo «Edición Tinta», como `og_participacion.py` y `og_escanos.py`.
Todas las cifras se leen y comprueban directamente contra `src/data/`.

Uso:
  python scripts/og_novedades.py                         genera todas las piezas (imágenes, reels y textos)
  python scripts/og_novedades.py legislaturas pce-1979   solo las piezas indicadas
  python scripts/og_novedades.py --sin-reel              solo imágenes y textos (sin MP4)
"""
from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from og_participacion import (
    AMARILLO,
    APAGADO,
    BLANCO,
    CSS_FUENTES,
    NEGRO,
    RAIZ,
    SALIDA,
    SUTIL,
    renderizar,
)

CONGRESO = RAIZ / 'src' / 'data' / 'congreso'
RUIZ_MATEOS_JSON = RAIZ / 'src' / 'data' / '1994' / 'europeas' / 'programas' / 'ruiz-mateos.json'
PCE_1979_JSON = RAIZ / 'src' / 'data' / '1979' / 'generales' / 'programas' / 'pce.json'
PCE_1982_JSON = RAIZ / 'src' / 'data' / '1982' / 'generales' / 'programas' / 'pce.json'
# Commit que amplió el archivo de programas: el resumen cuenta los programas que añadió y las cifras que sumó a los que ya estaban.
ARCHIVO_COMMIT = '3b1e6ac'
PIEZAS = ['legislaturas', 'ruiz-mateos-1994', 'pce-1979', 'pce-1982', 'archivo-programas']

LEGISLATURAS_ORDEN = [
    ('i', 'I', '1979–1982', False),
    ('ii', 'II', '1982–1986', False),
    ('iii', 'III', '1986–1989', False),
    ('iv', 'IV', '1989–1993', False),
    ('v', 'V', '1993–1996', False),
    ('vi', 'VI', '1996–2000', False),
    ('vii', 'VII', '2000–2004', False),
    ('viii', 'VIII', '2004–2008', False),
    ('ix', 'IX', '2008–2011', False),
    ('x', 'X', '2011–2015', True),
    ('xi', 'XI', '2016', True),
    ('xii', 'XII', '2016–2019', True),
    ('xiii', 'XIII', '2019', True),
    ('xiv', 'XIV', '2019–2023', True),
    ('xv', 'XV', '2023–2026', True),
]


def fmt_int(n: int) -> str:
    return f'{n:,}'.replace(',', '.')


def datos_legislaturas() -> dict:
    filas = []
    tot_partido = 0
    tot_diario = 0
    for slug, roman, years, es_partido in LEGISLATURAS_ORDEN:
        archivo = CONGRESO / slug / ('votaciones.json' if es_partido else 'totales.json')
        d = json.loads(archivo.read_text(encoding='utf-8'))
        n = len(d.get('votaciones', []))
        if es_partido:
            tot_partido += n
        else:
            tot_diario += n
        filas.append({'id': slug, 'roman': roman, 'years': years, 'n': n, 'partido': es_partido})
    max_n = max(f['n'] for f in filas)
    return {
        'filas': filas,
        'max_n': max_n,
        'tot_partido': tot_partido,
        'tot_diario': tot_diario,
        'total': tot_partido + tot_diario,
        'num_leg': len(filas),
    }


def datos_programa(ruta: Path) -> dict:
    d = json.loads(ruta.read_text(encoding='utf-8'))
    medidas = [m for m in d['medidas'] if not m.get('oculta')]
    return {
        'id': d['id'],
        'partido': d['partido'],
        'siglas': d['siglas'],
        'color': d['color'],
        'programa': d['programa'],
        'elecciones': d['elecciones'],
        'paginas': d['paginas'],
        'medidas': len(medidas),
        'bloques': len(d['bloques']),
        'secciones': len(d['secciones']),
        'cifras': len(d['cifras']),
    }


def pagina_legislaturas(d: dict, formato: str) -> str:
    ancho = formato == 'x'
    m = {
        'x': dict(
            w=1600, h=900, banda=14, pad='28px 60px 22px', wm=48, badge=22,
            titulo=96, hero=172, txt=23, kpi_n=48, kpi_t=18,
            row_h=33, row_f=19, bar=11, sec_t=34, nota=16, pie=22,
        ),
        'reel': dict(
            w=1080, h=1920, banda=18, pad='56px 56px 40px', wm=56, badge=28,
            titulo=134, hero=210, txt=28, kpi_n=62, kpi_t=22,
            row_h=40, row_f=23, bar=13, sec_t=42, nota=20, pie=26,
        ),
    }[formato]
    trama = f'radial-gradient({APAGADO} 1.3px, transparent 1.7px) 0 0 / 5px 5px'
    filas_html = ''.join(
        f'''<div class="leg">
              <span class="leg__r">{f['roman']}</span>
              <span class="leg__y">{f['years']}</span>
              <span class="leg__bar"><span class="b {'b--partido' if f['partido'] else 'b--diario'}" style="--w:{100 * f['n'] / d['max_n']:.2f}%"></span></span>
              <span class="leg__n">{fmt_int(f['n'])}</span>
            </div>'''
        for f in d['filas']
    )
    url = 'electosfera.es/legislaturas'
    return f"""<!doctype html><html lang="es"><meta charset="utf-8"><style>{CSS_FUENTES}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ width: {m['w']}px; height: {m['h']}px; font-family: Archivo, sans-serif; color: {BLANCO}; background: {NEGRO};
        border-top: {m['banda']}px solid {AMARILLO}; border-bottom: {m['banda'] // 2}px solid {AMARILLO}; overflow: hidden; }}
.card {{ height: 100%; display: flex; flex-direction: column; padding: {m['pad']}; }}
.cuerpo {{ display: {'grid' if ancho else 'block'}; grid-template-columns: 0.94fr 1.12fr; gap: 0 56px; align-items: start; }}
.cab {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 16px; border-bottom: 3px solid {AMARILLO}; }}
.wm {{ display: flex; align-items: center; font: 900 {m['wm']}px/1 BSD; letter-spacing: .01em; }}
.dot {{ width: .675em; height: .675em; margin: 0 .075em; border: .07em solid {BLANCO}; border-radius: 50%; background: {AMARILLO}; }}
.badge {{ padding: 6px 14px; background: {AMARILLO}; color: {NEGRO}; font: 800 {m['badge']}px/1.15 Archivo; white-space: nowrap; }}
.titulo {{ font: 900 {m['titulo']}px/.90 BSD; margin-top: 20px; letter-spacing: .005em; }}
.titulo span {{ display: block; color: {AMARILLO}; }}
.hero {{ margin-top: 16px; font: 900 {m['hero']}px/.86 BSD; color: {AMARILLO}; font-variant-numeric: tabular-nums; }}
.hero-txt {{ font: 700 {m['txt']}px/1.25 Archivo; margin-top: 8px; color: {BLANCO}; }}
.hero-txt b {{ color: {AMARILLO}; font-weight: 800; }}
.kpis {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; margin-top: 20px; padding-top: 16px; border-top: 3px solid {SUTIL}; }}
.kpi {{ display: flex; flex-direction: column; gap: 4px; }}
.kpi__n {{ font: 900 {m['kpi_n']}px/.95 BSD; color: {AMARILLO}; font-variant-numeric: tabular-nums; }}
.kpi__n--muted {{ color: {BLANCO}; }}
.kpi__t {{ font: 600 {m['kpi_t']}px/1.25 Archivo; color: {APAGADO}; }}
.leyenda {{ display: flex; flex-wrap: wrap; gap: 10px 24px; font: 600 {m['kpi_t']}px Archivo; color: {APAGADO}; margin: 18px 0 {'0' if ancho else '20px'}; }}
.leyenda span {{ display: inline-flex; align-items: center; gap: 10px; }}
.leyenda i {{ width: 32px; height: {m['bar']}px; background: {AMARILLO}; display: inline-block; }}
.leyenda i.diario {{ background: {trama}; }}
.sec-t {{ font: 900 {m['sec_t']}px/1 BSD; margin-bottom: 10px; {'' if ancho else f'padding-top: 18px; border-top: 3px solid {AMARILLO};'} }}
.sec-t span {{ color: {AMARILLO}; }}
.leg {{ display: grid; grid-template-columns: {m['row_f'] * 2.1}px {m['row_f'] * 5.6}px 1fr {m['row_f'] * 3.4}px; gap: 12px;
        align-items: center; height: {m['row_h']}px; border-bottom: 2px solid {SUTIL}; font: 700 {m['row_f']}px/1 Archivo; }}
.leg__r {{ font: 900 {m['row_f'] * 1.25}px/1 BSD; color: {AMARILLO}; }}
.leg__y {{ color: {APAGADO}; font-weight: 600; font-variant-numeric: tabular-nums; }}
.leg__bar {{ display: block; width: 100%; }}
.b {{ display: block; height: {m['bar']}px; width: calc(var(--w) * var(--k, 1)); }}
.b--partido {{ background: {AMARILLO}; }}
.b--diario {{ background: {trama}; }}
.leg__n {{ text-align: right; font-weight: 800; font-variant-numeric: tabular-nums; }}
.nota {{ margin-top: 12px; font: 500 {m['nota']}px/1.35 Archivo; color: {APAGADO}; }}
.cta {{ display: {'none' if ancho else 'block'}; margin-top: 22px; padding: 18px 22px; border: 3px solid {AMARILLO};
        font: 700 25px/1.28 Archivo; }}
.cta b {{ display: block; font: 900 50px/1 BSD; color: {AMARILLO}; margin-bottom: 8px; }}
.cta .badge {{ display: inline-block; margin-top: 14px; }}
.pie {{ margin-top: auto; display: {'flex' if ancho else 'none'}; justify-content: space-between; align-items: center;
        gap: 24px; padding-top: 16px; border-top: 4px solid {AMARILLO}; }}
.pie span:last-child {{ font: 800 {m['pie']}px Archivo; color: {APAGADO}; }}
</style><body><div class="card">
  <div class="cuerpo">
    <div class="cabeza">
      <div class="cab"><div class="wm">ELECT<span class="dot"></span>SFERA</div><span class="badge">CONGRESO · 1979–2026</span></div>
      <div class="titulo">LEGISLATURAS<span>DEL CONGRESO</span></div>
      <div class="hero"><span class="cuenta" data-v="{d['total']}">{fmt_int(d['total'])}</span></div>
      <p class="hero-txt">votaciones del Pleno en <b>{d['num_leg']} legislaturas</b>, con hemiciclo y ficha de cada partido</p>
      <div class="kpis">
        <div class="kpi"><span class="kpi__n cuenta" data-v="{d['tot_partido']}">{fmt_int(d['tot_partido'])}</span><span class="kpi__t">partido a partido y escaño a escaño (X–XV)</span></div>
        <div class="kpi"><span class="kpi__n kpi__n--muted cuenta" data-v="{d['tot_diario']}">{fmt_int(d['tot_diario'])}</span><span class="kpi__t">totales del Diario de Sesiones (I–IX)</span></div>
      </div>
      <div class="leyenda"><span><i></i>Partido a partido (X–XV)</span><span><i class="diario"></i>Totales del Diario (I–IX)</span></div>
    </div>
    <div class="datos">
      <div class="sec-t">VOTACIONES POR LEGISLATURA <span>· I A XV</span></div>
      {filas_html}
      <p class="nota">Datos abiertos del Congreso (X–XV, desde 2011) y Diarios de Sesiones en PDF (I–IX, 1979–2011). Qué votó cada partido y con quién coincidió.</p>
      <div class="cta"><b>CONSULTA QUÉ VOTÓ CADA PARTIDO</b>Busca cualquier votación por tema, fecha o legislatura y mira el hemiciclo escaño a escaño.<br><span class="badge">{url}</span></div>
    </div>
  </div>
  <div class="pie"><span class="badge">{url}</span><span>Congreso de los Diputados</span></div>
</div>
<script>
const fmt = (v) => Math.round(v).toLocaleString('es-ES');
const ease = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const show = (el, p, dy = 36) => {{ if (!el) return; el.style.opacity = ease(p); el.style.transform = `translateY(${{(1 - ease(p)) * dy}}px)`; }};
window.pintar = (t) => {{
  show(document.querySelector('.cab'), t / 0.04, 0);
  show(document.querySelector('.titulo'), (t - 0.02) / 0.06);
  const hero = document.querySelector('.hero');
  show(hero, (t - 0.07) / 0.06);
  const n = hero.querySelector('.cuenta');
  n.textContent = fmt(Number(n.dataset.v) * ease((t - 0.07) / 0.16));
  show(document.querySelector('.hero-txt'), (t - 0.20) / 0.05);
  show(document.querySelector('.kpis'), (t - 0.25) / 0.06);
  document.querySelectorAll('.kpis .cuenta').forEach((c) => {{
    c.textContent = fmt(Number(c.dataset.v) * ease((t - 0.25) / 0.10));
  }});
  show(document.querySelector('.leyenda'), (t - 0.34) / 0.05, 0);
  show(document.querySelector('.sec-t'), (t - 0.38) / 0.05);
  document.querySelectorAll('.leg').forEach((el, i) => {{
    const inicio = 0.41 + i * 0.018;
    show(el, (t - inicio) / 0.04, 18);
    el.querySelectorAll('.b').forEach((b) => b.style.setProperty('--k', ease((t - inicio) / 0.08)));
  }});
  show(document.querySelector('.nota'), (t - 0.78) / 0.05, 0);
  show(document.querySelector('.cta'), (t - 0.82) / 0.08);
}};
</script></body></html>"""


def pagina_programa(spec: dict, formato: str) -> str:
    ancho = formato == 'x'
    m = {
        'x': dict(
            w=1600, h=900, banda=14, pad='28px 60px 22px', wm=48, badge=22,
            titulo=88, lema=24, hero=142, kpi_n=48, kpi_t=17,
            sec_t=34, num=54, num_w=186, row_t=21, row_pad=13,
            gracias_t=32, gracias_p=18, pie=21,
        ),
        'reel': dict(
            w=1080, h=1920, banda=18, pad='48px 54px 36px', wm=54, badge=26,
            titulo=108, lema=28, hero=146, kpi_n=54, kpi_t=20,
            sec_t=38, num=68, num_w=234, row_t=25, row_pad=13,
            gracias_t=38, gracias_p=22, pie=24,
        ),
    }[formato]
    kpis_html = ''.join(
        f'<div class="kpi"><span class="kpi__n">{val}</span><span class="kpi__t">{lbl}</span></div>'
        for val, lbl in spec['kpis']
    )
    claves_html = ''.join(
        f'''<div class="clave">
              <span class="clave__n">{num}</span>
              <span class="clave__t"><b>{tit}</b>{desc}</span>
            </div>'''
        for num, tit, desc in spec['claves']
    )
    return f"""<!doctype html><html lang="es"><meta charset="utf-8"><style>{CSS_FUENTES}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ width: {m['w']}px; height: {m['h']}px; font-family: Archivo, sans-serif; color: {BLANCO}; background: {NEGRO};
        border-top: {m['banda']}px solid {AMARILLO}; border-bottom: {m['banda'] // 2}px solid {AMARILLO}; overflow: hidden; }}
.card {{ height: 100%; display: flex; flex-direction: column; padding: {m['pad']}; }}
.cuerpo {{ display: {'grid' if ancho else 'block'}; grid-template-columns: 0.94fr 1.08fr; gap: 0 56px; align-items: start; }}
.cab {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 16px; border-bottom: 3px solid {AMARILLO}; }}
.wm {{ display: flex; align-items: center; font: 900 {m['wm']}px/1 BSD; letter-spacing: .01em; }}
.dot {{ width: .675em; height: .675em; margin: 0 .075em; border: .07em solid {BLANCO}; border-radius: 50%; background: {AMARILLO}; }}
.badge {{ padding: 6px 14px; background: {AMARILLO}; color: {NEGRO}; font: 800 {m['badge']}px/1.15 Archivo; white-space: nowrap; }}
.etiqueta {{ display: inline-flex; align-items: center; gap: 12px; margin-top: 20px; font: 800 {m['badge'] * 0.9}px/1 Archivo; color: {APAGADO}; letter-spacing: .04em; text-transform: uppercase; }}
.swatch {{ width: 22px; height: 22px; background: {spec['swatch']}; border: 2px solid {BLANCO}; display: inline-block; }}
.titulo {{ font: 900 {m['titulo']}px/.94 BSD; margin-top: 18px; letter-spacing: .005em; }}
.titulo span {{ display: block; color: {AMARILLO}; }}
.lema {{ font: 700 {m['lema']}px/1.22 Archivo; color: {APAGADO}; margin-top: 10px; }}
.hero-wrap {{ display: flex; align-items: baseline; gap: 18px; margin-top: 14px; }}
.hero {{ font: 900 {m['hero']}px/.86 BSD; color: {AMARILLO}; font-variant-numeric: tabular-nums; }}
.hero-lbl {{ font: 800 {m['lema'] * 1.15}px/1.1 Archivo; color: {BLANCO}; }}
.kpis {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 16px; padding-top: 14px; border-top: 3px solid {SUTIL}; }}
.kpi {{ display: flex; flex-direction: column; gap: 3px; }}
.kpi__n {{ font: 900 {m['kpi_n']}px/.95 BSD; color: {BLANCO}; font-variant-numeric: tabular-nums; }}
.kpi__t {{ font: 600 {m['kpi_t']}px/1.2 Archivo; color: {APAGADO}; }}
.sec-t {{ font: 900 {m['sec_t']}px/1 BSD; margin-bottom: 6px; {'' if ancho else f'margin-top: 20px; padding-top: 16px; border-top: 3px solid {AMARILLO};'} }}
.sec-t span {{ color: {AMARILLO}; }}
.clave {{ display: grid; grid-template-columns: {m['num_w']}px 1fr; gap: 18px; align-items: center;
          padding: {m['row_pad']}px 0; border-bottom: 2px solid {SUTIL}; }}
.clave__n {{ font: 900 {m['num']}px/.95 BSD; color: {AMARILLO}; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.clave__t {{ font: 600 {m['row_t']}px/1.24 Archivo; color: {APAGADO}; }}
.clave__t b {{ display: block; color: {BLANCO}; font-weight: 800; margin-bottom: 3px; }}
.gracias {{ margin-top: {'16px' if ancho else '20px'}; padding: {'14px 18px' if ancho else '16px 20px'};
            border-left: 6px solid {AMARILLO}; background: #141414; }}
.gracias b {{ display: block; font: 900 {m['gracias_t']}px/1 BSD; color: {AMARILLO}; letter-spacing: .01em; margin-bottom: 5px; }}
.gracias p {{ font: 600 {m['gracias_p']}px/1.3 Archivo; color: {BLANCO}; }}
.cta {{ display: {'none' if ancho else 'block'}; margin-top: 18px; padding: 16px 20px; border: 3px solid {AMARILLO};
        font: 700 23px/1.26 Archivo; }}
.cta b {{ display: block; font: 900 44px/1 BSD; color: {AMARILLO}; margin-bottom: 6px; }}
.cta .badge {{ display: inline-block; margin-top: 12px; font-size: 23px; }}
.pie {{ margin-top: auto; display: {'flex' if ancho else 'none'}; justify-content: space-between; align-items: center;
        gap: 24px; padding-top: 16px; border-top: 4px solid {AMARILLO}; }}
.pie span:last-child {{ font: 800 {m['pie']}px Archivo; color: {APAGADO}; }}
</style><body><div class="card">
  <div class="cuerpo">
    <div class="cabeza">
      <div class="cab"><div class="wm">ELECT<span class="dot"></span>SFERA</div><span class="badge">{spec['badge']}</span></div>
      <div class="etiqueta"><i class="swatch"></i>{spec['etiqueta']}</div>
      <div class="titulo">{spec['titulo_1']}<span>{spec['titulo_2']}</span></div>
      <p class="lema">{spec['lema']}</p>
      <div class="hero-wrap">
        <div class="hero"><span class="cuenta" data-v="{spec['total_medidas']}">{spec['total_medidas']}</span></div>
        <div class="hero-lbl">{spec.get('hero_lbl', 'propuestas<br>transcritas')}</div>
      </div>
      <div class="kpis">{kpis_html}</div>
    </div>
    <div class="datos">
      <div class="sec-t">{spec.get('sec_titulo', 'LAS CLAVES DEL PROGRAMA')} <span>· {spec['anio']}</span></div>
      {claves_html}
      <div class="gracias">
        <b>{spec['gracias_titulo']}</b>
        <p>{spec['gracias_texto']}</p>
      </div>
      <div class="cta"><b>{spec.get('cta_titulo', 'LEE EL PROGRAMA COMPLETO')}</b>{spec.get('cta_texto', 'Todas las propuestas, las cifras y el PDF original con texto buscable.')}<br><span class="badge">{spec['url']}</span></div>
    </div>
  </div>
  <div class="pie"><span class="badge">{spec['url']}</span><span>{spec['pie_fuente']}</span></div>
</div>
<script>
const fmt = (v) => Math.round(v).toLocaleString('es-ES');
const ease = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const show = (el, p, dy = 36) => {{ if (!el) return; el.style.opacity = ease(p); el.style.transform = `translateY(${{(1 - ease(p)) * dy}}px)`; }};
window.pintar = (t) => {{
  show(document.querySelector('.cab'), t / 0.04, 0);
  show(document.querySelector('.etiqueta'), (t - 0.02) / 0.05, 16);
  show(document.querySelector('.titulo'), (t - 0.04) / 0.07);
  show(document.querySelector('.lema'), (t - 0.10) / 0.06, 20);
  const hero = document.querySelector('.hero-wrap');
  show(hero, (t - 0.14) / 0.06);
  const n = hero.querySelector('.cuenta');
  n.textContent = fmt(Number(n.dataset.v) * ease((t - 0.14) / 0.16));
  show(document.querySelector('.kpis'), (t - 0.28) / 0.06);
  show(document.querySelector('.sec-t'), (t - 0.34) / 0.05);
  document.querySelectorAll('.clave').forEach((el, i) => {{
    show(el, (t - (0.38 + i * 0.08)) / 0.07, 24);
  }});
  show(document.querySelector('.gracias'), (t - 0.72) / 0.08, 24);
  show(document.querySelector('.cta'), (t - 0.82) / 0.08, 24);
}};
</script></body></html>"""


def textos_legislaturas(d: dict) -> str:
    return f"""# Legislaturas del Congreso (I a XV) · textos para redes

## Instagram (reel: legislaturas-reel.mp4, portada: legislaturas-portada.png)

🏛️ Ya puedes consultar en Electosfera las {fmt_int(d['total'])} votaciones del Pleno del Congreso desde 1979.

Son {d['num_leg']} legislaturas completas, de la I a la XV:
▪️ {fmt_int(d['tot_partido'])} votaciones partido a partido y diputado a diputado (X a XV legislatura, 2011–2026), con el hemiciclo escaño a escaño.
▪️ {fmt_int(d['tot_diario'])} votaciones extraídas de los Diarios de Sesiones (I a IX legislatura, 1979–2011), con los totales y enlace al PDF oficial.
▪️ En la ficha de cada partido puedes ver su historial de voto a través de las legislaturas y con quién coincide.

👉 Explora todas las legislaturas en electosfera.es/legislaturas (enlace en la bio).

Datos: Congreso de los Diputados (Datos Abiertos y Diarios de Sesiones).

#Congreso #Legislaturas #Votaciones #PolíticaEspañola #DatosAbiertos #Electosfera

## X (imagen: legislaturas-x.png)

🏛️ Nueva sección: las {d['num_leg']} legislaturas del Congreso (1979–2026) y sus {fmt_int(d['total'])} votaciones del Pleno.

X–XV: {fmt_int(d['tot_partido'])} partido a partido y hemiciclo escaño a escaño.
I–IX: {fmt_int(d['tot_diario'])} totales del Diario de Sesiones.

electosfera.es/legislaturas
#Congreso #Electosfera
"""


def textos_ruiz_mateos(p: dict) -> str:
    return f"""# Agrupación Ruiz-Mateos · Europeas 1994 · textos para redes

## Instagram (reel: ruiz-mateos-1994-reel.mp4, portada: ruiz-mateos-1994-portada.png)

📜 Nuevo programa histórico en Electosfera: Agrupación de Electores José María Ruiz-Mateos (Elecciones Europeas del 12 de junio de 1994).

Bajo el lema «{p['programa']}», el folleto de {p['paginas']} páginas reúne {p['medidas']} propuestas y {p['cifras']} cifras concretas:
▪️ 10 propuestas sobre Exterior y UE: referéndum para rechazar Maastricht y salida del Mercado Común para renegociar.
▪️ Dólar a 180 pesetas, aranceles proteccionistas, campaña «Compre español» e intereses bancarios en torno al 6 %.
▪️ Triplicar el presupuesto de la Iglesia Católica, límite de dos reelecciones y carreras universitarias de cinco cursos.
▪️ Una única derogación: el Decreto-Ley Boyer sobre alquileres y horarios comerciales.

🙏 Nuestro agradecimiento a la Biblioteca del Senado (@senadoesp) por reproducir digitalmente el folleto original (Madrid, 1994 · signatura C-80-1) para este archivo. Lo hemos transcrito línea a línea y publicado con capa de texto buscable.

👉 Lee el programa completo y descarga el PDF en electosfera.es/1994/europeas/partidos/ruiz-mateos (enlace en la bio).

#ArchivoElectoral #Europeas1994 #RuizMateos #Senado #HistoriaPolítica #Electosfera

## X (imagen: ruiz-mateos-1994-x.png)

📜 Programa de la Agrupación Ruiz-Mateos (Europeas 1994): {p['medidas']} propuestas, no a Maastricht, dólar a 180 ptas y PDF buscable.

🙏 Gracias a la Biblioteca del @Senadoesp por el folleto original (C-80-1).

electosfera.es/1994/europeas/partidos/ruiz-mateos
"""


def textos_pce_1979(p: dict) -> str:
    return f"""# PCE · Generales 1979 · textos para redes

## Instagram (reel: pce-1979-reel.mp4, portada: pce-1979-portada.png)

📜 Nuevo programa histórico en Electosfera: Partido Comunista de España (Elecciones Generales del 1 de marzo de 1979).

Aprobado por el Comité Central del PCE en enero de 1979 bajo el lema «{p['programa']}», el folleto de {p['paginas']} páginas reúne {p['medidas']} propuestas en {p['secciones']} apartados y {p['cifras']} compromisos con cifra:
▪️ La enseñanza es el apartado más largo (16 propuestas): obligatoria y gratuita hasta los 16 años y preescolar de 4 a 6 años.
▪️ 300.000 puestos de trabajo al año, 1,5 millones de viviendas dignas en cuatro años y subida del 25 % en las pensiones en 1979.
▪️ Un Congreso de 400 diputados en vez de 350 y voto efectivo para los emigrantes.
▪️ Ingreso en el Mercado Común, oposición a la OTAN, ley de divorcio y regulación del aborto.

🙏 Muchas gracias al Archivo Histórico del PCE por escanear el folleto original (Biblioteca Auxiliar, catálogo n.º 0986) para este proyecto. Lo hemos separado página a página, transcrito y publicado con texto buscable.

👉 Consulta las {p['medidas']} propuestas y el PDF original en electosfera.es/1979/generales/partidos/pce (enlace en la bio).

#ArchivoElectoral #Transición #PCE #Generales1979 #ArchivoHistóricoPCE #Electosfera

## X (imagen: pce-1979-x.png)

📜 Programa del PCE (Generales 1979): {p['medidas']} propuestas, 300.000 empleos al año, Congreso de 400 diputados, CEE sí / OTAN no y PDF buscable.

🙏 Gracias al Archivo Histórico del PCE (cat. 0986) por escanear el folleto original.

electosfera.es/1979/generales/partidos/pce
"""


def datos_archivo() -> dict:
    """Cuenta los programas que añadió `ARCHIVO_COMMIT` y las cifras que sumó a los programas que ya estaban."""
    def git(*args: str) -> str:
        return subprocess.run(['git', *args], cwd=RAIZ, capture_output=True, check=True).stdout.decode('utf-8')

    def leer(rev: str, ruta: str) -> dict:
        return json.loads(git('show', f'{rev}:{ruta}').lstrip('\ufeff'))

    nuevos, revisados = [], []
    for linea in git('show', '--name-status', '--format=', ARCHIVO_COMMIT).splitlines():
        estado, _, ruta = linea.partition('\t')
        if '/programas/' in ruta and ruta.endswith('.json') and ruta.count('/') >= 4:
            (nuevos if estado == 'A' else revisados if estado == 'M' else []).append(ruta)
    tipos: Counter = Counter()
    comunidades, anios = set(), set()
    medidas = paginas = 0
    mayor = (0, '', '')
    lista = []
    for ruta in nuevos:
        partes = ruta.split('/')
        anio, tipo = partes[2], partes[3]
        d = leer(ARCHIVO_COMMIT, ruta)
        n = len([m for m in d.get('medidas', []) if not m.get('oculta')])
        tipos[tipo] += 1
        anios.add(int(anio))
        if tipo == 'autonomicas':
            comunidades.add(partes[4])
        medidas += n
        paginas += d.get('paginas') or 0
        if n > mayor[0]:
            mayor = (n, d['siglas'], anio)
        lista.append({'archivo': Path(ruta).stem, 'anio': int(anio), 'tipo': tipo, 'siglas': d['siglas'], 'comunidad': d.get('comunidad', ''), 'medidas': n})
    cifras_nuevas = con_cifras = 0
    for ruta in revisados:
        antes = len(leer(f'{ARCHIVO_COMMIT}^', ruta).get('cifras', []))
        despues = len(leer(ARCHIVO_COMMIT, ruta).get('cifras', []))
        if despues > antes:
            cifras_nuevas += despues - antes
            con_cifras += 1
    return {
        'programas': len(nuevos), 'tipos': tipos, 'comunidades': len(comunidades),
        'desde': min(anios), 'hasta': max(anios), 'medidas': medidas, 'paginas': paginas,
        'mayor': mayor, 'cifras_nuevas': cifras_nuevas, 'con_cifras': con_cifras, 'lista': lista,
    }


def textos_pce_1982(p: dict) -> str:
    return f"""# PCE · Generales 1982 · textos para redes

## Instagram (reel: pce-1982-reel.mp4, portada: pce-1982-portada.png)

📜 Nuevo programa histórico en Electosfera: Partido Comunista de España (Elecciones Generales del 28 de octubre de 1982).

Aprobado por el Comité Central del PCE los días 15 y 16 de septiembre de 1982, el folleto de {p['paginas']} páginas reúne {p['medidas']} propuestas en {p['secciones']} apartados y {p['cifras']} compromisos con cifra:
▪️ Un millón de empleos en cuatro años, con 300.000 millones de pesetas más de inversión pública cada año.
▪️ Jornada de 40 horas en 1983 (meta: 35), cinco semanas de vacaciones y jubilación voluntaria a los 64 años (meta: 60).
▪️ Salario mínimo de 37.000 pesetas al mes y el 25 % del presupuesto del Estado para la enseñanza, con un máximo de 30 alumnos por aula.
▪️ Referéndum sobre la OTAN en seis meses, por una España neutral, y entrada en el Mercado Común defendiendo los intereses de España.
▪️ Tras el 23F, un apartado propio contra el terrorismo y el golpismo.

🙏 Muchas gracias al Archivo Histórico de CCOO de Andalucía por digitalizar el folleto (signatura F39) y autorizar su publicación. Lo hemos transcrito y publicado con texto buscable.

👉 Consulta las {p['medidas']} propuestas y el PDF original en electosfera.es/1982/generales/partidos/pce (enlace en la bio).

#ArchivoElectoral #Transición #PCE #Generales1982 #CCOOAndalucía #Electosfera

## X (vídeo: pce-1982-reel-v3.mp4 · imagen alternativa: pce-1982-x-v3.png)

¿Qué proponía el PCE en 1982?

Un millón de empleos nuevos en cuatro años y una jornada de 40 horas en 1983, con la meta de llegar a 35.

Lee las 50 propuestas en https://electosfera.es/1982/generales/partidos/pce

Digitalización del Archivo Histórico de CCOO de Andalucía.

## Alt text

- **Imagen de X (`pce-1982-x-v3.png`)**
  Portada del programa electoral del Partido Comunista de España para las generales del 28 de octubre de 1982. Contiene 50 propuestas en 16 apartados. Digitalización del Archivo Histórico de CCOO de Andalucía, signatura F39.

- **Portada de Instagram (`pce-1982-portada.png`)**
  Ficha resumen de Electosfera del programa del PCE (Generales 1982): {p['medidas']} propuestas, {p['paginas']} páginas, {p['secciones']} apartados y {p['cifras']} cifras. Destaca un millón de empleos, jornada de 40 horas, el 25 % del presupuesto para la enseñanza y el referéndum sobre la OTAN.
"""


def textos_archivo(a: dict) -> str:
    t = a['tipos']
    return f"""# Archivo de programas · {a['programas']} programas nuevos · textos para redes

## Instagram (reel: archivo-programas-reel.mp4, portada: archivo-programas-portada.png)

Reel de 16 s en 7 escenas, con cortes en el pulso. Pista: `sonidos/21-archivo-pulso-124bpm.mp3` (124 BPM, La menor).

📚 El archivo de programas de Electosfera crece: {a['programas']} programas electorales nuevos, de {a['desde']} a {a['hasta']}.

▪️ {t['autonomicas']} programas autonómicos de {a['comunidades']} comunidades: de Andalucía y Galicia a Navarra, Canarias o la Comunitat Valenciana.
▪️ {t['municipales']} programas municipales, de Barcelona y Palma a Agramunt, Bellpuig o Benifaió.
▪️ {fmt_int(a['medidas'])} propuestas transcritas en {fmt_int(a['paginas'])} páginas. El más largo, {a['mayor'][1]} ({a['mayor'][2]}), con {fmt_int(a['mayor'][0])}.
▪️ Además, {a['cifras_nuevas']} cifras nuevas en {a['con_cifras']} programas que ya estaban publicados.

Cada programa tiene sus propuestas por temas, sus cifras y el PDF original.

👉 Busca el de tu comunidad o tu municipio en electosfera.es (enlace en la bio).

#ArchivoElectoral #ProgramasElectorales #Autonómicas #Municipales #Electosfera

## X (vídeo: archivo-programas-reel-v5.mp4 · imagen alternativa: archivo-programas-x-v5.png)

¿Qué proponían los partidos en tu comunidad o municipio?

Sumamos {a['programas']} programas de {a['desde']} a {a['hasta']} al archivo. Hay {t['autonomicas']} autonómicos de {a['comunidades']} comunidades, {t['municipales']} municipales y {t['europeas']} europeo.

Consulta las {fmt_int(a['medidas'])} propuestas y los PDF originales en https://electosfera.es

## Alt text

- **Imagen de X (`archivo-programas-x-v5.png`)**
  Treinta portadas de igual tamaño ilustran los 59 programas de elecciones celebradas entre 1999 y 2024. Los 45 autonómicos, 13 municipales y 1 europeo reúnen 21.826 propuestas.

- **Portada de Instagram (`archivo-programas-portada.png`)**
  Ficha resumen de Electosfera: {a['programas']} programas nuevos de {a['desde']} a {a['hasta']}, con {fmt_int(a['medidas'])} propuestas y {fmt_int(a['paginas'])} páginas. Son {t['autonomicas']} autonómicos de {a['comunidades']} comunidades y {t['municipales']} municipales, y {a['cifras_nuevas']} cifras nuevas en programas ya publicados.
"""


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    con_reel = '--sin-reel' not in sys.argv
    elegidas = set(args) if args else set(PIEZAS)
    SALIDA.mkdir(exist_ok=True)

    if 'legislaturas' in elegidas:
        d_leg = datos_legislaturas()
        renderizar(lambda f: pagina_legislaturas(d_leg, f), 'legislaturas', con_reel)
        ruta_txt = SALIDA / 'legislaturas-textos.md'
        ruta_txt.write_text(textos_legislaturas(d_leg), encoding='utf-8')
        print(ruta_txt.relative_to(RAIZ))

    if 'ruiz-mateos-1994' in elegidas:
        p_rm = datos_programa(RUIZ_MATEOS_JSON)
        spec_rm = {
            'badge': 'EUROPEAS · 12J 1994',
            'etiqueta': 'ARCHIVO HISTÓRICO · NUEVO PROGRAMA',
            'swatch': '#4a64a8',
            'titulo_1': 'AGRUPACIÓN',
            'titulo_2': 'RUIZ-MATEOS',
            'lema': f'«{p_rm["programa"]}»',
            'total_medidas': p_rm['medidas'],
            'anio': '1994',
            'kpis': [
                (str(p_rm['paginas']), 'páginas en PDF buscable'),
                (str(p_rm['cifras']), 'compromisos con cifra'),
                ('1', 'ley derogada (Decreto Boyer)'),
            ],
            'claves': [
                ('10', 'Exterior y Unión Europea', 'Referéndum sobre Maastricht y salida del Mercado Común para renegociar.'),
                ('180 ptas', 'Política económica y aranceles', 'Cambio del dólar a 180 pesetas, campaña «Compre español» e intereses al 6 %.'),
                ('×3', 'Iglesia, política y educación', 'Triplicar el presupuesto de la Iglesia, máximo 2 reelecciones y carreras de 5 cursos.'),
                ('15', 'Plan de choque en 15 puntos', 'Menos cuotas, IRPF e IVA, pisos vacíos al mercado y 3 líneas de alta velocidad.'),
            ],
            'gracias_titulo': 'GRACIAS A LA BIBLIOTECA DEL SENADO',
            'gracias_texto': 'Reproducción digital del folleto original (Madrid, 1994 · signatura C-80-1), transcrito línea a línea para este archivo.',
            'url': 'electosfera.es/1994/europeas/partidos/ruiz-mateos',
            'pie_fuente': 'Cortesía de la Biblioteca del Senado',
        }
        renderizar(lambda f: pagina_programa(spec_rm, f), 'ruiz-mateos-1994', con_reel)
        ruta_txt = SALIDA / 'ruiz-mateos-1994-textos.md'
        ruta_txt.write_text(textos_ruiz_mateos(p_rm), encoding='utf-8')
        print(ruta_txt.relative_to(RAIZ))

    if 'pce-1979' in elegidas:
        p_pce = datos_programa(PCE_1979_JSON)
        spec_pce = {
            'badge': 'GENERALES · 1M 1979',
            'etiqueta': 'ARCHIVO HISTÓRICO · NUEVO PROGRAMA',
            'swatch': p_pce['color'],
            'titulo_1': 'PCE · 1979',
            'titulo_2': 'PARTIDO COMUNISTA',
            'lema': f'«{p_pce["programa"]}»',
            'total_medidas': p_pce['medidas'],
            'anio': '1979',
            'kpis': [
                (str(p_pce['paginas']), 'páginas en PDF buscable'),
                (str(p_pce['secciones']), 'apartados temáticos'),
                (str(p_pce['cifras']), 'compromisos con cifra'),
            ],
            'claves': [
                ('16', 'Enseñanza: el apartado más largo', 'Obligatoria y gratuita hasta los 16 años y preescolar para niños de 4 a 6 años.'),
                ('300.000', 'Empleo, vivienda y pensiones', '300.000 empleos al año, 1,5 M de viviendas en 4 años y +25 % en pensiones.'),
                ('400', 'Reforma electoral y derechos', 'Congreso de 400 diputados, ley de divorcio, aborto regulado y voto emigrante.'),
                ('CEE sí', 'Política exterior y autonomías', 'Ingreso en el Mercado Común, no a la OTAN y apoyo a los Estatutos.'),
            ],
            'gracias_titulo': 'GRACIAS AL ARCHIVO HISTÓRICO DEL PCE',
            'gracias_texto': 'Escaneo del folleto original (Comité Central, enero de 1979 · catálogo n.º 0986), transcrito con texto buscable.',
            'url': 'electosfera.es/1979/generales/partidos/pce',
            'pie_fuente': 'Cortesía del Archivo Histórico del PCE',
        }
        renderizar(lambda f: pagina_programa(spec_pce, f), 'pce-1979', con_reel)
        ruta_txt = SALIDA / 'pce-1979-textos.md'
        ruta_txt.write_text(textos_pce_1979(p_pce), encoding='utf-8')
        print(ruta_txt.relative_to(RAIZ))


    if 'pce-1982' in elegidas:
        p_82 = datos_programa(PCE_1982_JSON)
        spec_82 = {
            'badge': 'GENERALES · 28O 1982',
            'etiqueta': 'ARCHIVO HISTÓRICO · NUEVO PROGRAMA',
            'swatch': p_82['color'],
            'titulo_1': 'PCE · 1982',
            'titulo_2': 'PARTIDO COMUNISTA',
            'lema': 'Comité Central, 15 y 16 de septiembre de 1982',
            'total_medidas': p_82['medidas'],
            'anio': '1982',
            'kpis': [
                (str(p_82['paginas']), 'páginas en PDF buscable'),
                (str(p_82['secciones']), 'apartados temáticos'),
                (str(p_82['cifras']), 'compromisos con cifra'),
            ],
            'claves': [
                ('1 M', 'Empleo e inversión pública', 'Un millón de empleos en 4 años y 300.000 M de pesetas más de inversión cada año.'),
                ('40 h', 'Jornada, vacaciones y jubilación', 'Jornada de 40 horas en 1983 (meta: 35), 5 semanas de vacaciones y jubilación a los 64.'),
                ('25 %', 'Enseñanza y salario mínimo', 'Un cuarto del presupuesto para la enseñanza, 30 alumnos por aula y salario mínimo de 37.000 pesetas.'),
                ('OTAN no', 'Neutralidad y Mercado Común', 'Referéndum sobre la OTAN en 6 meses y entrada en el Mercado Común. Y tras el 23F, contra el golpismo.'),
            ],
            'gracias_titulo': 'GRACIAS AL ARCHIVO HISTÓRICO DE CCOO DE ANDALUCÍA',
            'gracias_texto': 'Digitalización del folleto original (signatura F39) y autorización para publicarlo, transcrito con texto buscable.',
            'url': 'electosfera.es/1982/generales/partidos/pce',
            'pie_fuente': 'Cortesía del Archivo Histórico de CCOO de Andalucía',
        }
        renderizar(lambda f: pagina_programa(spec_82, f), 'pce-1982', con_reel)
        ruta_txt = SALIDA / 'pce-1982-textos.md'
        ruta_txt.write_text(textos_pce_1982(p_82), encoding='utf-8')
        print(ruta_txt.relative_to(RAIZ))

    if 'archivo-programas' in elegidas:
        a = datos_archivo()
        t = a['tipos']
        spec_a = {
            'badge': f"{a['desde']}–{a['hasta']}",
            'etiqueta': 'ARCHIVO DE PROGRAMAS · NOVEDADES',
            'swatch': AMARILLO,
            'titulo_1': f"{a['programas']} PROGRAMAS",
            'titulo_2': 'NUEVOS EN EL ARCHIVO',
            'lema': 'Autonómicas, municipales y europeas, con el PDF original',
            'total_medidas': a['medidas'],
            'anio': f"{a['desde']}–{a['hasta']}",
            'kpis': [
                (str(a['programas']), 'programas nuevos'),
                (str(a['comunidades']), 'comunidades autónomas'),
                (fmt_int(a['paginas']), 'páginas en PDF'),
            ],
            'sec_titulo': 'LO QUE LLEGA',
            'claves': [
                (str(t['autonomicas']), 'Programas autonómicos', f"De {a['comunidades']} comunidades: Andalucía, Galicia, Navarra, Canarias, Madrid, Valencia y más."),
                (str(t['municipales']), 'Programas municipales', 'De Barcelona y Palma a Agramunt, Bellpuig, Benifaió o Algeciras.'),
                (fmt_int(a['mayor'][0]), 'El programa más largo', f"{a['mayor'][1]} ({a['mayor'][2]}): {fmt_int(a['mayor'][0])} propuestas en un solo programa."),
                (f"+{a['cifras_nuevas']}", 'Cifras en programas ya publicados', f"{a['con_cifras']} programas ya publicados suman sus compromisos con cifra."),
            ],
            'gracias_titulo': 'TODO EN UN MISMO FORMATO',
            'gracias_texto': 'Cada programa tiene sus propuestas por temas, sus cifras, sus plazos y el PDF original.',
            'cta_titulo': 'BUSCA EL DE TU TIERRA',
            'cta_texto': 'Programas de tu comunidad y de tu municipio, elección a elección.',
            'url': 'electosfera.es',
            'pie_fuente': 'Archivo de programas de Electosfera',
        }
        # El reel de esta pieza tiene escenas y pista propias: lo dibuja `og_archivo_reel.py`.
        renderizar(lambda f: pagina_programa(spec_a, f), 'archivo-programas', False)
        if con_reel:
            subprocess.run([sys.executable, str(Path(__file__).with_name('og_archivo_reel.py'))], check=True)
        ruta_txt = SALIDA / 'archivo-programas-textos.md'
        ruta_txt.write_text(textos_archivo(a), encoding='utf-8')
        print(ruta_txt.relative_to(RAIZ))


if __name__ == '__main__':
    main()
