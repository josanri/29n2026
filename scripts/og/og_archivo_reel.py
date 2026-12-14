"""Reel vertical (1080 × 1920) de los programas nuevos del archivo, con escenas que cambian al compás de una pista propia.

La pista va a `BPM` pulsos por minuto y dura `PULSOS` pulsos: 8 compases de 4/4 y 2 pulsos de salida. Cada escena empieza
en un pulso y cada animación se mide en pulsos, de modo que los cortes, los golpes y las cifras caen sobre el bombo.
Los datos salen de `datos_archivo()` de `og_novedades.py` (commit `ARCHIVO_COMMIT`).

Escenas (pulso de inicio):
  0  59 programas nuevos, 1999–2024
  4  21.826 propuestas transcritas, con una retícula que se llena
  8  45 programas autonómicos de 14 comunidades
  14 13 programas municipales
  18 Programas por año
  22 El programa más largo y las cifras nuevas
  26 Cierre: «Busca el de tu tierra» y electosfera.es

Salida:
  stories/archivo-programas-reel.mp4          reel con la pista
  stories/sonidos/21-archivo-pulso-124bpm.mp3 la pista sola, para reutilizarla

Uso: python scripts/og/og_archivo_reel.py   (desde la raíz o desde scripts/og)
Requiere: playwright con chromium, ffmpeg y `npm install` (las fuentes salen de node_modules).
"""
from __future__ import annotations

import json
import math
import random
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sonidos_reels as sr  # noqa: E402
from og_novedades import datos_archivo  # noqa: E402
from og_participacion import AMARILLO, APAGADO, BLANCO, CSS_FUENTES, NEGRO, RAIZ, SALIDA, SUTIL  # noqa: E402

BPM = 124
PULSO = 60 / BPM
PULSOS = 34
FPS = 30
DURACION = PULSOS * PULSO
CORTES = [4, 8, 14, 18, 22, 26]
PISTA = SALIDA / 'sonidos' / f'21-archivo-pulso-{BPM}bpm.mp3'

# Municipio de cada programa municipal, por el nombre de su archivo.
MUNICIPIOS = {
    'erc-acord-agramunt': 'Agramunt',
    'compromis-vilamarxant': 'Vilamarxant',
    'cs-barcelona': 'Barcelona',
    'cup-bellpuig': 'Bellpuig',
    'cup-sant-celoni': 'Sant Celoni',
    'erc-vilanova': 'Vilanova i la Geltrú',
    'guanyem-palma': 'Palma',
    'pcpe-catalunya': 'Cataluña',
    'compromis-benifaio': 'Benifaió',
    'compromis-betera': 'Bétera',
    'compromis-novelda': 'Novelda',
    'prune-algeciras': 'Algeciras',
    'unidas-pinto': 'Pinto',
}


def corto(comunidad: str) -> str:
    for prefijo in ('Comunidad Foral de ', 'Comunidad de ', 'Principado de ', 'Región de '):
        if comunidad.startswith(prefijo):
            return comunidad[len(prefijo):]
    return comunidad


def datos_reel() -> dict:
    a = datos_archivo()
    lista = a['lista']
    autonomicas = Counter(corto(p['comunidad']) for p in lista if p['tipo'] == 'autonomicas')
    municipales = [p for p in lista if p['tipo'] == 'municipales']
    faltan = [p['archivo'] for p in municipales if p['archivo'] not in MUNICIPIOS]
    if faltan:
        sys.exit(f'Falta el municipio de: {", ".join(faltan)}')
    por_anio = Counter(p['anio'] for p in lista)
    return {
        'programas': a['programas'], 'medidas': a['medidas'], 'paginas': a['paginas'],
        'desde': a['desde'], 'hasta': a['hasta'],
        'autonomicas': a['tipos']['autonomicas'], 'municipales_n': a['tipos']['municipales'],
        'comunidades': sorted(autonomicas.items(), key=lambda kv: (-kv[1], kv[0])),
        'municipios': sorted(({'lugar': MUNICIPIOS[p['archivo']], 'siglas': p['siglas'], 'anio': p['anio']} for p in municipales),
                             key=lambda m: (m['anio'], m['lugar'])),
        'anios': sorted(por_anio.items()),
        'mayor': {'medidas': a['mayor'][0], 'siglas': a['mayor'][1], 'anio': a['mayor'][2]},
        'cifras_nuevas': a['cifras_nuevas'], 'con_cifras': a['con_cifras'],
        'cortes': CORTES, 'pulsos': PULSOS,
    }


# ---------------------------------------------------------------------------
# Página
# ---------------------------------------------------------------------------

PAGINA = """<!doctype html><html lang="es"><meta charset="utf-8"><style>__CSS__
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1080px; height: 1920px; overflow: hidden; background: __NEGRO__; color: __BLANCO__; font-family: Archivo, sans-serif;
       border-top: 18px solid __AMARILLO__; border-bottom: 9px solid __AMARILLO__; position: relative; }
.bsd { font-family: BSD; font-weight: 900; line-height: .9; }
.am { color: __AMARILLO__; }
.cab { position: absolute; left: 60px; right: 60px; top: 46px; display: flex; justify-content: space-between; align-items: center;
       padding-bottom: 18px; border-bottom: 3px solid __AMARILLO__; }
.wm { display: flex; align-items: center; font: 900 58px/1 BSD; letter-spacing: .01em; }
.dot { width: .675em; height: .675em; margin: 0 .075em; border: .07em solid __BLANCO__; border-radius: 50%; background: __AMARILLO__; }
.badge { padding: 7px 16px; background: __AMARILLO__; color: __NEGRO__; font: 800 26px/1.15 Archivo; white-space: nowrap; }
.escena { position: absolute; left: 60px; right: 60px; top: 190px; bottom: 150px; display: none; flex-direction: column; justify-content: center; }
.etq { font: 800 30px/1 Archivo; letter-spacing: .06em; text-transform: uppercase; color: __APAGADO__; }
.metro { position: absolute; left: 60px; right: 60px; bottom: 56px; display: grid; grid-template-columns: repeat(32, 1fr); gap: 6px; }
.metro i { height: 14px; background: __SUTIL__; }
.metro i.on { background: #8a7420; }
.metro i.now { background: __AMARILLO__; }
.cortina { position: absolute; inset: -20px 0; background: __AMARILLO__; transform: translateX(-110%); z-index: 9; }
/* 1 */
#e1 .n { font-size: 560px; color: __AMARILLO__; letter-spacing: -.02em; transform-origin: 30% 60%; }
#e1 .l1, #e1 .l2 { font-size: 170px; }
#e1 .badge { align-self: flex-start; margin-top: 36px; font-size: 44px; padding: 10px 22px; }
/* 2 */
#e2 .n { font-size: 300px; color: __AMARILLO__; font-variant-numeric: tabular-nums; margin-top: 18px; }
#e2 .l1 { font-size: 130px; }
#e2 .sub { font: 700 34px/1.25 Archivo; color: __APAGADO__; margin-top: 14px; }
#e2 .reti { display: grid; grid-template-columns: repeat(30, 1fr); gap: 5px; margin-top: 40px; }
#e2 .reti i { aspect-ratio: 1; background: __SUTIL__; }
#e2 .reti i.on { background: __AMARILLO__; }
#e2 .pag { align-self: flex-start; margin-top: 34px; font: 900 64px/1 BSD; padding: 12px 22px; border: 4px solid __AMARILLO__; }
/* 3 */
.titular { display: flex; align-items: baseline; gap: 26px; }
.titular .n { font-size: 330px; color: __AMARILLO__; }
.titular .t { font-size: 108px; }
.titular .t small { display: block; font: 700 34px/1.2 Archivo; color: __APAGADO__; margin-top: 10px; }
.chips { display: flex; flex-wrap: wrap; gap: 16px; margin-top: 50px; }
.chip { display: inline-flex; align-items: stretch; font: 800 44px/1 Archivo; border: 3px solid __BLANCO__; }
.chip span { padding: 14px 18px; }
.chip b { padding: 14px 18px; background: __AMARILLO__; color: __NEGRO__; font: 900 50px/1 BSD; display: flex; align-items: center; }
/* 4 */
.pueblos { display: grid; grid-template-columns: 1fr 1fr; gap: 6px 36px; margin-top: 34px; }
.pueblo { padding: 12px 0 12px 18px; border-left: 6px solid __AMARILLO__; }
.pueblo b { display: block; font: 900 68px/1 BSD; }
.pueblo span { font: 700 28px/1.2 Archivo; color: __APAGADO__; }
/* 5 */
#e5 .t { font-size: 150px; }
.barras { margin-top: 50px; display: flex; flex-direction: column; gap: 18px; }
.barra { display: grid; grid-template-columns: 150px 1fr 90px; align-items: center; gap: 18px; }
.barra .a { font: 900 66px/1 BSD; }
.barra .b { height: 66px; background: __AMARILLO__; transform-origin: left center; }
.barra .c { font: 900 66px/1 BSD; color: __AMARILLO__; text-align: right; }
/* 6 */
#e6 .n { font-size: 330px; color: __AMARILLO__; font-variant-numeric: tabular-nums; margin-top: 10px; }
#e6 .q { font: 800 44px/1.2 Archivo; }
#e6 .q span { color: __APAGADO__; font-weight: 700; }
#e6 .sep { height: 4px; background: __AMARILLO__; margin: 60px 0 50px; transform-origin: left center; }
#e6 .m { font-size: 260px; color: __BLANCO__; }
#e6 .m span { color: __AMARILLO__; }
/* 7 */
#e7 { align-items: flex-start; }
#e7 .wm { font-size: 150px; }
#e7 .t { font-size: 190px; color: __AMARILLO__; margin-top: 70px; }
#e7 .p { font: 700 44px/1.3 Archivo; margin-top: 30px; max-width: 900px; }
#e7 .badge { margin-top: 56px; font-size: 64px; padding: 16px 30px; transform-origin: left center; }
#e7 .pie { margin-top: 70px; padding-top: 26px; border-top: 3px solid __SUTIL__; font: 800 34px/1.3 Archivo; color: __APAGADO__; align-self: stretch; }
</style><body>
<div class="cab"><div class="wm">ELECT<span class="dot"></span>SFERA</div><span class="badge">ARCHIVO DE PROGRAMAS</span></div>

<section class="escena" id="e1">
  <div class="etq">Nuevo en el archivo</div>
  <div class="bsd n">0</div>
  <div class="bsd l1">PROGRAMAS</div>
  <div class="bsd l2 am">ELECTORALES</div>
  <span class="badge"></span>
</section>

<section class="escena" id="e2">
  <div class="bsd l1">PROPUESTAS</div>
  <div class="bsd n">0</div>
  <div class="sub">transcritas una a una, con su tema y sus cifras</div>
  <div class="reti"></div>
  <div class="pag"></div>
</section>

<section class="escena" id="e3">
  <div class="titular"><div class="bsd n"></div><div class="bsd t">AUTONÓMICOS<small></small></div></div>
  <div class="chips"></div>
</section>

<section class="escena" id="e4">
  <div class="titular"><div class="bsd n"></div><div class="bsd t">MUNICIPALES<small>de grandes ciudades y de pueblos</small></div></div>
  <div class="pueblos"></div>
</section>

<section class="escena" id="e5">
  <div class="etq">Programas nuevos por año</div>
  <div class="bsd t"></div>
  <div class="barras"></div>
</section>

<section class="escena" id="e6">
  <div class="etq">El programa más largo</div>
  <div class="bsd n">0</div>
  <div class="q"></div>
  <div class="sep"></div>
  <div class="bsd m"></div>
  <div class="q"></div>
</section>

<section class="escena" id="e7">
  <div class="wm">ELECT<span class="dot"></span>SFERA</div>
  <div class="bsd t">BUSCA EL DE<br>TU TIERRA</div>
  <p class="p">Los programas de tu comunidad y de tu municipio, elección a elección, con el PDF original.</p>
  <span class="badge">electosfera.es</span>
  <div class="pie"></div>
</section>

<div class="metro"></div>
<div class="cortina"></div>

<script>
const D = __DATA__;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const fmt = (v) => String(Math.round(v)).replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.');
const clamp = (x) => Math.min(1, Math.max(0, x));
const ease = (x) => 1 - Math.pow(1 - clamp(x), 3);
const back = (x) => { x = clamp(x); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
// Golpe de cada pulso: 1 en el bombo y cae antes del siguiente.
const golpe = (b) => Math.exp(-7 * (((b % 1) + 1) % 1));
const show = (el, p, dx = 0, dy = 40) => {
  el.style.opacity = clamp(p * 1.4);
  el.style.transform = `translate(${(1 - ease(p)) * dx}px, ${(1 - ease(p)) * dy}px)`;
};
const pop = (el, p) => { el.style.opacity = clamp(p * 2); el.style.transform = `scale(${0.6 + 0.4 * back(p)})`; };

// Contenido
$('#e1 .badge').textContent = `${D.desde}–${D.hasta}`;
$('#e2 .pag').textContent = `${fmt(D.paginas)} PÁGINAS DE PDF`;
const celdas = 600;
$('#e2 .reti').innerHTML = '<i></i>'.repeat(celdas);
$('#e3 .n').textContent = D.autonomicas;
$('#e3 .t small').textContent = `de ${D.comunidades.length} comunidades`;
$('#e3 .chips').innerHTML = D.comunidades.map(([c, n]) => `<span class="chip"><span>${c}</span><b>${n}</b></span>`).join('');
$('#e4 .n').textContent = D.municipales_n;
$('#e4 .pueblos').innerHTML = D.municipios.map((m) => `<div class="pueblo"><b>${m.lugar}</b><span>${m.siglas} · ${m.anio}</span></div>`).join('');
$('#e5 .t').innerHTML = `DE ${D.desde} A <span class="am">${D.hasta}</span>`;
const maxAnio = Math.max(...D.anios.map(([, n]) => n));
$('#e5 .barras').innerHTML = D.anios.map(([a, n]) => `<div class="barra"><span class="a">${a}</span><i class="b" style="width:${(n / maxAnio) * 100}%"></i><span class="c">${n}</span></div>`).join('');
const q6 = $$('#e6 .q');
q6[0].innerHTML = `propuestas · ${D.mayor.siglas} <span>(${D.mayor.anio})</span>`;
$('#e6 .m').innerHTML = `<span>+</span>${D.cifras_nuevas}`;
q6[1].innerHTML = `cifras nuevas <span>en ${D.con_cifras} programas que ya estaban publicados</span>`;
$('#e7 .pie').textContent = `${D.programas} programas · ${fmt(D.medidas)} propuestas · ${D.desde}–${D.hasta}`;
$('.metro').innerHTML = '<i></i>'.repeat(32);

const inicios = [0, ...D.cortes];
const escenas = $$('.escena');

window.pintar = (b) => {
  // Escena activa y pulso local.
  let k = 0;
  for (let i = 0; i < inicios.length; i++) if (b >= inicios[i]) k = i;
  escenas.forEach((el, i) => { el.style.display = i === k ? 'flex' : 'none'; });
  const lb = b - inicios[k];
  const g = golpe(b);
  $('.cab').style.opacity = k === 6 ? clamp(1 - lb * 2) : 1;

  // Cortina amarilla en cada corte: entra medio pulso antes y sale medio pulso después.
  let cx = -110;
  for (const c of D.cortes) {
    const p = (b - (c - 0.5)) / 1;
    if (p >= 0 && p <= 1) cx = -110 + 220 * (p < 0.5 ? ease(p * 2) * 0.5 : 0.5 + (1 - Math.pow(1 - (p - 0.5) * 2, 2)) * 0.5);
  }
  $('.cortina').style.transform = `translateX(${cx}%)`;

  // Metrónomo: un cuadro por pulso de los 8 compases.
  $$('.metro i').forEach((el, i) => { el.className = b >= i + 1 ? 'on' : b >= i ? 'now' : ''; });

  if (k === 0) {
    const e = $('#e1');
    show($('.etq', e), lb / 0.5, 0, 20);
    const n = $('.n', e);
    n.textContent = fmt(D.programas * ease(lb / 0.75));
    n.style.transform = `scale(${(lb < 0.3 ? 1.5 - 0.5 * back(lb / 0.3) : 1) + 0.05 * g})`;
    show($('.l1', e), (lb - 1) / 0.4, -200, 0);
    show($('.l2', e), (lb - 2) / 0.4, 200, 0);
    pop($('.badge', e), (lb - 3) / 0.35);
  } else if (k === 1) {
    const e = $('#e2');
    show($('.l1', e), lb / 0.4, 0, 30);
    const p = ease(lb / 2.75);
    $('.n', e).textContent = fmt(D.medidas * p);
    $('.n', e).style.transform = `scale(${1 + 0.03 * g})`;
    show($('.sub', e), (lb - 0.5) / 0.5, 0, 20);
    const llenas = Math.round(celdas * p);
    $$('.reti i', e).forEach((el, i) => { el.className = i < llenas ? 'on' : ''; });
    pop($('.pag', e), (lb - 3) / 0.35);
  } else if (k === 2) {
    const e = $('#e3');
    pop($('.n', e), lb / 0.35);
    show($('.t', e), (lb - 0.25) / 0.4, 80, 0);
    $$('.chip', e).forEach((el, i) => pop(el, (lb - 1 - i * 0.25) / 0.3));
    $('.n', e).style.transform += ` scale(${1 + 0.04 * g})`;
  } else if (k === 3) {
    const e = $('#e4');
    pop($('.n', e), lb / 0.35);
    show($('.t', e), (lb - 0.25) / 0.4, 80, 0);
    $$('.pueblo', e).forEach((el, i) => show(el, (lb - 0.5 - i * 0.2) / 0.3, -60, 0));
  } else if (k === 4) {
    const e = $('#e5');
    show($('.etq', e), lb / 0.4, 0, 20);
    show($('.t', e), (lb - 0.25) / 0.4, 0, 40);
    $$('.barra', e).forEach((el, i) => {
      const p = (lb - 0.75 - i * 0.18) / 0.45;
      el.style.opacity = clamp(p * 3);
      $('.b', el).style.transform = `scaleX(${back(p)})`;
    });
  } else if (k === 5) {
    const e = $('#e6');
    show($('.etq', e), lb / 0.4, 0, 20);
    $('.n', e).textContent = fmt(D.mayor.medidas * ease(lb / 1.5));
    $('.n', e).style.transform = `scale(${1 + 0.03 * g})`;
    show(q6[0], (lb - 0.5) / 0.5, 0, 20);
    $('.sep', e).style.transform = `scaleX(${ease((lb - 1.75) / 0.4)})`;
    pop($('.m', e), (lb - 2) / 0.35);
    show(q6[1], (lb - 2.5) / 0.5, 0, 20);
  } else {
    const e = $('#e7');
    show($('.wm', e), lb / 0.5, 0, 30);
    $('.dot', e).style.transform = `scale(${1 + 0.25 * g})`;
    show($('.t', e), (lb - 1) / 0.5, -120, 0);
    show($('.p', e), (lb - 2) / 0.5, 0, 30);
    const s = $('.badge', e);
    pop(s, (lb - 3) / 0.35);
    if (lb > 3.35) s.style.transform = `scale(${1 + 0.06 * g})`;
    show($('.pie', e), (lb - 4) / 0.5, 0, 20);
  }
};
</script></body></html>"""


def pagina(datos: dict) -> str:
    html = PAGINA.replace('__CSS__', CSS_FUENTES).replace('__DATA__', json.dumps(datos, ensure_ascii=False))
    for nombre, valor in {'__AMARILLO__': AMARILLO, '__NEGRO__': NEGRO, '__BLANCO__': BLANCO, '__APAGADO__': APAGADO, '__SUTIL__': SUTIL}.items():
        html = html.replace(nombre, valor)
    return html


# ---------------------------------------------------------------------------
# Pista: La menor, Am–F–C–G por compás, con golpe y cortina sonora en cada corte de escena
# ---------------------------------------------------------------------------

ACORDES = [[57, 60, 64], [53, 57, 60], [60, 64, 67], [55, 59, 62]]  # Am, F, C, G
BAJOS = [33, 29, 36, 31]


def add_ruido(L: list[float], R: list[float], t0: float, dur: float, amp: float, subida: bool, rng: random.Random) -> None:
    """Platillo (cae desde `t0`) o subida de ruido (crece hasta `t0 + dur`), con paso alto sencillo."""
    i0 = int(t0 * sr.SR)
    largo = int(dur * sr.SR)
    prev = 0.0
    for k in range(largo):
        idx = i0 + k
        if idx < 0 or idx >= sr.N:
            continue
        x = k / largo
        env = x ** 2.2 if subida else math.exp(-4.5 * x)
        n = rng.uniform(-1.0, 1.0)
        s = (n - prev) * env * amp
        prev = n * 0.7
        L[idx] += s
        R[idx] += s * 0.9


def pista() -> None:
    sr.DURACION = DURACION
    sr.N = int(sr.SR * DURACION)
    L, R = [0.0] * sr.N, [0.0] * sr.N
    rng = random.Random(2124)
    for b in range(PULSOS - 1):
        t = b * PULSO
        compas, tiempo = divmod(b, 4)
        acorde = ACORDES[compas % 4]
        corte = b in CORTES or b == 0
        sr.add_kick(L, R, t, amp=0.85 if corte else 0.7, f_hi=160.0, f_lo=46.0, decay=8.0)
        if b >= 4 and tiempo in (1, 3):
            sr.add_snare(L, R, t, amp=0.32, decay=20.0, rng=rng)
        if b >= 4:
            sr.add_hat(L, R, t + PULSO / 2, amp=0.2, decay=28.0, pan=0.2, rng=rng)
        if b >= 8:
            for s in (1, 3):
                sr.add_hat(L, R, t + s * PULSO / 4, amp=0.08, decay=90.0, pan=-0.3, rng=rng)
        # Bajo a contratiempo, en octavas que se alternan de pulso en pulso.
        bajo = BAJOS[compas % 4] + (12 if b % 2 else 0)
        sr.add_tone(L, R, t + PULSO / 2, PULSO * 0.42, sr.midi_hz(bajo), amp=0.22, wave_type='warm', attack=0.006, decay=5.0)
        # Acordes cortos de órgano en el 1 y en el «y» del 3.
        if tiempo in (0, 2):
            inicio = t if tiempo == 0 else t + PULSO / 2
            for i, nota in enumerate(acorde):
                sr.add_tone(L, R, inicio, PULSO * 0.5, sr.midi_hz(nota), amp=0.07, wave_type='organ', attack=0.004, decay=7.0, pan=(i - 1) * 0.35)
        # Arpegio a semicorcheas en las escenas de listas (pulsos 8–26).
        if 8 <= b < 26:
            for s in range(4):
                nota = acorde[(b * 4 + s) % 3] + 12 * (1 + (s == 3))
                sr.add_tone(L, R, t + s * PULSO / 4, PULSO * 0.22, sr.midi_hz(nota), amp=0.06, wave_type='pluck', attack=0.002, decay=14.0, pan=0.4 if s % 2 else -0.4)
        if corte:
            add_ruido(L, R, t, 1.6, 0.22, False, rng)
    for c in CORTES:
        add_ruido(L, R, c * PULSO - PULSO, PULSO, 0.16, True, rng)
    # Golpe final y acorde largo.
    final = (PULSOS - 2) * PULSO
    for i, nota in enumerate(ACORDES[0]):
        sr.add_tone(L, R, final, PULSO * 2, sr.midi_hz(nota), amp=0.1, wave_type='strings', attack=0.01, decay=1.2, pan=(i - 1) * 0.4)
    L, R = sr.add_stereo_delay(L, R, PULSO * 0.75, feedback=0.3, mix=0.25)
    PISTA.parent.mkdir(parents=True, exist_ok=True)
    sr.guardar_mp3(L, R, PISTA)
    print(PISTA.relative_to(RAIZ))


# ---------------------------------------------------------------------------

def main() -> None:
    datos = datos_reel()
    pista()
    destino = SALIDA / 'archivo-programas-reel.mp4'
    total = math.ceil(DURACION * FPS)
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        navegador = p.chromium.launch()
        hoja = navegador.new_page(viewport={'width': 1080, 'height': 1920})
        html = Path(tmp) / 'reel.html'
        html.write_text(pagina(datos), encoding='utf-8')
        hoja.goto(html.as_uri())
        hoja.evaluate('document.fonts.ready')
        for i in range(total):
            hoja.evaluate(f'window.pintar({i / FPS / PULSO})')
            hoja.screenshot(path=str(Path(tmp) / f'f{i:04d}.png'))
        # Fotogramas sueltos para revisar cada escena.
        revision = SALIDA / 'archivo-programas-reel-escenas'
        revision.mkdir(exist_ok=True)
        for c, fin in zip([0, *CORTES], [*CORTES, PULSOS]):
            hoja.evaluate(f'window.pintar({fin - 0.6})')
            hoja.screenshot(path=str(revision / f'pulso-{c:02d}.png'))
        navegador.close()
        subprocess.run([
            'ffmpeg', '-y', '-loglevel', 'error',
            '-framerate', str(FPS), '-i', str(Path(tmp) / 'f%04d.png'),
            '-i', str(PISTA),
            '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
            '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
            '-profile:v', 'main', '-level:v', '4.0', '-g', str(FPS * 2),
            '-r', str(FPS), '-pix_fmt', 'yuv420p',
            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
            '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest',
            '-movflags', '+faststart', str(destino),
        ], check=True)
    print(destino.relative_to(RAIZ))


if __name__ == '__main__':
    main()
