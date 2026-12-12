"""Genera 10 pistas de fondo (14 s, MP3 a 192 kbps) con distintos BPM y estilos para los reels de Electosfera.

No usa muestras externas ni música con derechos: cada pista se sintetiza en Python (44,1 kHz, estéreo) y se codifica
con ffmpeg. Todas entran suave (0,3 s), salen suave (1,5 s) y quedan normalizadas al mismo nivel para compararlas bien.

Salida: stories/sonidos/<nn>-<slug>-<bpm>bpm.mp3 y stories/sonidos/README.md
Uso:    python scripts/sonidos_reels.py
"""
from __future__ import annotations

import array
import math
import random
import subprocess
import tempfile
import wave
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / 'stories' / 'sonidos'
SR = 44100
DURACION = 14.0
N = int(SR * DURACION)
TWO_PI = 2.0 * math.pi


def midi_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def env_fade(i: int, total: int, fade_in: float = 0.3, fade_out: float = 1.5) -> float:
    t = i / SR
    rem = (total - 1 - i) / SR
    g = 1.0
    if t < fade_in:
        g *= t / fade_in
    if rem < fade_out:
        g *= max(0.0, rem / fade_out)
    return g


def lowpass_1pole(buf: list[float], cutoff_hz: float) -> list[float]:
    rc = 1.0 / (TWO_PI * cutoff_hz)
    dt = 1.0 / SR
    alpha = dt / (rc + dt)
    out = [0.0] * len(buf)
    y = 0.0
    for i, x in enumerate(buf):
        y += alpha * (x - y)
        out[i] = y
    return out


def add_stereo_delay(L: list[float], R: list[float], delay_s: float, feedback: float = 0.42, mix: float = 0.35) -> tuple[list[float], list[float]]:
    """Eco estéreo ping-pong sencillo para dar espacio a acordes y arpegios."""
    d_l = int(delay_s * SR)
    d_r = int(delay_s * 1.5 * SR)
    oL = list(L)
    oR = list(R)
    for i in range(N):
        if i >= d_l:
            oL[i] += oR[i - d_l] * feedback * mix
        if i >= d_r:
            oR[i] += oL[i - d_r] * feedback * mix
    return oL, oR


def add_kick(L: list[float], R: list[float], t0: float, amp: float = 0.7, f_hi: float = 145.0, f_lo: float = 48.0, decay: float = 9.0) -> None:
    i0 = int(t0 * SR)
    length = int(0.45 * SR)
    for k in range(length):
        idx = i0 + k
        if idx >= N:
            break
        t = k / SR
        phase = TWO_PI * (f_lo * t + (f_hi - f_lo) * (1.0 - math.exp(-32.0 * t)) / 32.0)
        s = amp * math.sin(phase) * math.exp(-decay * t)
        L[idx] += s
        R[idx] += s


def add_hat(L: list[float], R: list[float], t0: float, amp: float = 0.14, decay: float = 65.0, pan: float = 0.0, rng: random.Random | None = None) -> None:
    rng = rng or random
    i0 = int(t0 * SR)
    length = int(0.12 * SR)
    gl = amp * (0.5 - 0.5 * pan) * 1.4
    gr = amp * (0.5 + 0.5 * pan) * 1.4
    prev = 0.0
    for k in range(length):
        idx = i0 + k
        if idx >= N:
            break
        t = k / SR
        n = rng.uniform(-1.0, 1.0)
        # Filtro paso alto simple para quitar graves al charles.
        hp = n - prev
        prev = n * 0.85
        s = hp * math.exp(-decay * t)
        L[idx] += s * gl
        R[idx] += s * gr


def add_snare(L: list[float], R: list[float], t0: float, amp: float = 0.35, decay: float = 18.0, rng: random.Random | None = None) -> None:
    rng = rng or random
    i0 = int(t0 * SR)
    length = int(0.28 * SR)
    for k in range(length):
        idx = i0 + k
        if idx >= N:
            break
        t = k / SR
        body = math.sin(TWO_PI * 185.0 * t) * math.exp(-22.0 * t) * 0.55
        noise = rng.uniform(-1.0, 1.0) * math.exp(-decay * t) * 0.65
        s = amp * (body + noise)
        L[idx] += s
        R[idx] += s


def add_tone(
    L: list[float], R: list[float], t0: float, dur: float, freq: float,
    amp: float = 0.25, wave_type: str = 'sine', attack: float = 0.01, decay: float = 4.0, pan: float = 0.0,
) -> None:
    i0 = int(t0 * SR)
    length = int(dur * SR)
    gl = amp * math.cos((pan + 1.0) * math.pi / 4.0)
    gr = amp * math.sin((pan + 1.0) * math.pi / 4.0)
    for k in range(length):
        idx = i0 + k
        if idx >= N:
            break
        t = k / SR
        a = min(1.0, t / attack) if attack > 0 else 1.0
        env = a * math.exp(-decay * t)
        if t > dur - 0.02:
            env *= max(0.0, (dur - t) / 0.02)
        p = (freq * t) % 1.0
        if wave_type == 'sine':
            v = math.sin(TWO_PI * freq * t)
        elif wave_type == 'tri':
            v = 4.0 * abs(p - 0.5) - 1.0
        elif wave_type == 'warm':
            v = 0.72 * math.sin(TWO_PI * freq * t) + 0.22 * math.sin(TWO_PI * 2 * freq * t) + 0.06 * math.sin(TWO_PI * 3 * freq * t)
        elif wave_type == 'ep':
            # Piano eléctrico suave: fundamental + armónico que cae rápido.
            v = 0.75 * math.sin(TWO_PI * freq * t) + 0.25 * math.sin(TWO_PI * 2 * freq * t) * math.exp(-6.0 * t)
        elif wave_type == 'wood':
            # Golpe de madera / marimba.
            v = 0.8 * math.sin(TWO_PI * freq * t) + 0.2 * math.sin(TWO_PI * 3.98 * freq * t) * math.exp(-18.0 * t)
        elif wave_type == 'pulse':
            # Onda cuadrada/pulso 25 % (estilo 8-bit / chiptune).
            v = 1.0 if p < 0.25 else -1.0
        elif wave_type == 'organ':
            # Órgano house 90s (armónicos impares + octava).
            v = (0.55 * math.sin(TWO_PI * freq * t)
                 + 0.28 * math.sin(TWO_PI * 2 * freq * t)
                 + 0.14 * math.sin(TWO_PI * 3 * freq * t)
                 + 0.08 * math.sin(TWO_PI * 4 * freq * t))
        elif wave_type == 'strings':
            # Cuerda desafinada suave (dos ondas cálidas en estéreo).
            v = (0.45 * math.sin(TWO_PI * freq * t)
                 + 0.30 * math.sin(TWO_PI * freq * 1.004 * t)
                 + 0.18 * math.sin(TWO_PI * 2 * freq * 0.997 * t)
                 + 0.07 * math.sin(TWO_PI * 3 * freq * t))
        elif wave_type == 'pluck':
            # Cuerda pulsada (guitarra/pizzicato) con armónicos que decaen rápido.
            v = (0.65 * math.sin(TWO_PI * freq * t)
                 + 0.25 * math.sin(TWO_PI * 2 * freq * t) * math.exp(-10.0 * t)
                 + 0.10 * math.sin(TWO_PI * 3 * freq * t) * math.exp(-18.0 * t))
        elif wave_type == 'brass':
            # Metales cálidos con entrada suave de armónicos.
            br = min(1.0, t / 0.06)
            v = (0.50 * math.sin(TWO_PI * freq * t)
                 + 0.28 * br * math.sin(TWO_PI * 2 * freq * t)
                 + 0.15 * br * math.sin(TWO_PI * 3 * freq * t)
                 + 0.07 * br * math.sin(TWO_PI * 4 * freq * t))
        else:
            v = 2.0 * p - 1.0
        s = v * env
        L[idx] += s * gl
        R[idx] += s * gr


def gen_01_tinta() -> tuple[list[float], list[float]]:
    """120 BPM · Pulso Tinta (clásico Electosfera mejorado con sub-bajo cálido)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(101)
    beat = 60.0 / 120.0
    bass_notes = [45, 45, 48, 43]  # A2, A2, C3, G2
    step = 0
    t = 0.0
    while t < DURACION:
        add_kick(L, R, t, amp=0.68, f_hi=150.0, f_lo=50.0, decay=9.5)
        add_hat(L, R, t + beat * 0.5, amp=0.14, decay=70.0, pan=0.15 if step % 2 else -0.15, rng=rng)
        if step % 2 == 0:
            note = bass_notes[(step // 2) % len(bass_notes)]
            add_tone(L, R, t, beat * 1.8, midi_hz(note), amp=0.22, wave_type='warm', attack=0.015, decay=2.4)
        step += 1
        t += beat
    return L, R


def gen_02_teletipo() -> tuple[list[float], list[float]]:
    """128 BPM · Teletipo / Redacción (tic-tac ágil de datos y noticias)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(202)
    step_s = 60.0 / 128.0 / 4.0  # semicorcheas
    t = 0.0
    i = 0
    while t < DURACION:
        if i % 4 == 0:
            add_kick(L, R, t, amp=0.52, f_hi=135.0, f_lo=52.0, decay=12.0)
        if i % 8 == 4:
            add_tone(L, R, t, 0.09, 1180.0, amp=0.16, wave_type='wood', attack=0.002, decay=42.0, pan=-0.2)
        # Tic de reloj en cada semicorchea con acento sutil
        amp = 0.11 if i % 2 == 0 else 0.055
        add_hat(L, R, t, amp=amp, decay=95.0, pan=0.25 if i % 4 == 2 else -0.1, rng=rng)
        if i % 16 in (0, 6, 10):
            add_tone(L, R, t, step_s * 3.5, midi_hz(50), amp=0.20, wave_type='tri', attack=0.005, decay=6.5)
        i += 1
        t += step_s
    return L, R


def gen_03_hemiciclo() -> tuple[list[float], list[float]]:
    """96 BPM · Hemiciclo Solemne (acordes graves y pulso pausado, institucional)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(303)
    beat = 60.0 / 96.0
    chords = [
        [50, 57, 62, 65],  # Dm
        [46, 53, 58, 62],  # Bb
        [48, 55, 60, 64],  # C
        [45, 52, 57, 64],  # A(sus/5)
    ]
    bar = beat * 4.0
    for b in range(int(DURACION / bar) + 1):
        t0 = b * bar
        ch = chords[b % len(chords)]
        for k, m in enumerate(ch):
            pan = -0.35 + 0.23 * k
            add_tone(L, R, t0, bar * 1.05, midi_hz(m), amp=0.13, wave_type='warm', attack=0.18, decay=0.75, pan=pan)
        for q in range(4):
            tq = t0 + q * beat
            if q in (0, 2):
                add_kick(L, R, tq, amp=0.45, f_hi=100.0, f_lo=44.0, decay=8.0)
            add_hat(L, R, tq + beat * 0.5, amp=0.06, decay=55.0, pan=0.1, rng=rng)
    return L, R


def gen_04_archivo_lofi() -> tuple[list[float], list[float]]:
    """88 BPM · Archivo Lo-Fi (piano eléctrico cálido y ritmo suave, ideal para historia)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(404)
    beat = 60.0 / 88.0
    chords = [
        [57, 60, 64, 67],  # Am7
        [53, 57, 60, 64],  # Fmaj7
        [50, 53, 57, 60],  # Dm7
        [52, 57, 59, 64],  # Esus4
    ]
    bar = beat * 4.0
    for b in range(int(DURACION / bar) + 1):
        t0 = b * bar
        ch = chords[b % len(chords)]
        for k, m in enumerate(ch):
            # Pequeño rasgueo cálido
            add_tone(L, R, t0 + k * 0.025, bar * 0.95, midi_hz(m), amp=0.15, wave_type='ep', attack=0.02, decay=1.1, pan=-0.3 + 0.2 * k)
        add_kick(L, R, t0, amp=0.50, f_hi=110.0, f_lo=46.0, decay=10.0)
        add_kick(L, R, t0 + beat * 2.5, amp=0.38, f_hi=105.0, f_lo=46.0, decay=11.0)
        add_snare(L, R, t0 + beat * 1.0, amp=0.18, decay=24.0, rng=rng)
        add_snare(L, R, t0 + beat * 3.0, amp=0.18, decay=24.0, rng=rng)
        for e in range(8):
            add_hat(L, R, t0 + e * beat * 0.5, amp=0.055 if e % 2 == 0 else 0.035, decay=60.0, pan=0.2 if e % 2 else -0.2, rng=rng)
    return lowpass_1pole(L, 5200.0), lowpass_1pole(R, 5200.0)


def gen_05_minimal_data() -> tuple[list[float], list[float]]:
    """108 BPM · Minimal Data (arpegio de marimba limpia y percusión seca, estilo periodismo de datos)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(505)
    eighth = 60.0 / 108.0 / 2.0
    pattern = [62, 69, 65, 69, 64, 69, 67, 69, 60, 67, 64, 67, 62, 67, 65, 69]
    i = 0
    t = 0.0
    while t < DURACION:
        note = pattern[i % len(pattern)]
        pan = -0.35 if i % 2 == 0 else 0.35
        add_tone(L, R, t, eighth * 1.6, midi_hz(note), amp=0.20, wave_type='wood', attack=0.004, decay=7.5, pan=pan)
        if i % 4 == 0:
            add_kick(L, R, t, amp=0.52, f_hi=125.0, f_lo=50.0, decay=11.0)
            add_tone(L, R, t, eighth * 3.5, midi_hz(38 if (i // 8) % 2 == 0 else 36), amp=0.22, wave_type='sine', attack=0.01, decay=3.0)
        if i % 4 == 2:
            add_hat(L, R, t, amp=0.10, decay=85.0, pan=-0.15, rng=rng)
        i += 1
        t += eighth
    return L, R


def gen_06_synth80s() -> tuple[list[float], list[float]]:
    """116 BPM · Synthwave 80s (bajo analógico, arpegio retro y caja marcada, aire 1979–1994)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(606)
    eighth = 60.0 / 116.0 / 2.0
    roots = [45, 45, 41, 43]  # A, A, F, G
    arp_offsets = [12, 19, 24, 19]
    i = 0
    t = 0.0
    while t < DURACION:
        root = roots[(i // 8) % len(roots)]
        add_tone(L, R, t, eighth * 0.9, midi_hz(root), amp=0.24, wave_type='saw', attack=0.005, decay=6.5)
        arp = root + arp_offsets[i % len(arp_offsets)]
        add_tone(L, R, t, eighth * 0.95, midi_hz(arp), amp=0.11, wave_type='tri', attack=0.006, decay=5.5, pan=0.35 if i % 2 else -0.35)
        if i % 4 == 0:
            add_kick(L, R, t, amp=0.65, f_hi=155.0, f_lo=48.0, decay=9.5)
        if i % 4 == 2:
            add_snare(L, R, t, amp=0.32, decay=15.0, rng=rng)
        add_hat(L, R, t, amp=0.08, decay=75.0, pan=0.2, rng=rng)
        i += 1
        t += eighth
    return lowpass_1pole(L, 4800.0), lowpass_1pole(R, 4800.0)


def gen_07_urgente() -> tuple[list[float], list[float]]:
    """136 BPM · Última Hora (pulso rápido y tenso para recuentos o noticias rápidas)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(707)
    step = 60.0 / 136.0 / 2.0
    i = 0
    t = 0.0
    while t < DURACION:
        if i % 2 == 0:
            add_kick(L, R, t, amp=0.62, f_hi=160.0, f_lo=52.0, decay=12.0)
        if i % 4 == 2:
            add_snare(L, R, t, amp=0.22, decay=26.0, rng=rng)
        add_hat(L, R, t, amp=0.11 if i % 2 else 0.06, decay=90.0, pan=-0.2 if i % 2 else 0.2, rng=rng)
        # Pulso de sintetizador en La menor
        note = 57 if i % 8 != 6 else 60
        if i % 2 == 0 or i % 8 == 7:
            add_tone(L, R, t, step * 0.85, midi_hz(note), amp=0.17, wave_type='tri', attack=0.004, decay=9.0, pan=0.15)
        i += 1
        t += step
    return L, R


def gen_08_documental() -> tuple[list[float], list[float]]:
    """80 BPM · Documental Pausa (colchón cálido y notas espaciadas, tono narrativo)."""
    L, R = [0.0] * N, [0.0] * N
    beat = 60.0 / 80.0
    # Fondo continuo suave en Do / Sol
    for m, pan, a in [(48, -0.25, 0.14), (55, 0.25, 0.12), (60, 0.0, 0.09)]:
        add_tone(L, R, 0.0, DURACION, midi_hz(m), amp=a, wave_type='warm', attack=0.8, decay=0.08, pan=pan)
    melody = [(0, 67), (2, 64), (4, 62), (6, 60), (8, 67), (10, 69), (12, 64), (14, 62), (16, 60)]
    for b, m in melody:
        t0 = b * beat
        if t0 < DURACION - 0.5:
            add_tone(L, R, t0, beat * 2.4, midi_hz(m), amp=0.18, wave_type='ep', attack=0.03, decay=1.3, pan=0.2 if b % 4 == 0 else -0.2)
    t = 0.0
    while t < DURACION:
        add_kick(L, R, t, amp=0.35, f_hi=85.0, f_lo=42.0, decay=7.5)
        t += beat * 2.0
    return lowpass_1pole(L, 3800.0), lowpass_1pole(R, 3800.0)


def gen_09_deep_editorial() -> tuple[list[float], list[float]]:
    """122 BPM · Deep Editorial (bombo a negras, charles a contratiempo y acordes modernos)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(909)
    beat = 60.0 / 122.0
    chords = [
        [57, 60, 64, 67],  # Am7
        [55, 59, 62, 67],  # G6
        [53, 57, 60, 64],  # Fmaj7
        [52, 55, 59, 62],  # Em7
    ]
    i = 0
    t = 0.0
    while t < DURACION:
        add_kick(L, R, t, amp=0.68, f_hi=140.0, f_lo=46.0, decay=10.5)
        add_hat(L, R, t + beat * 0.5, amp=0.16, decay=42.0, pan=0.22, rng=rng)
        if i % 2 == 1:
            add_snare(L, R, t, amp=0.16, decay=28.0, rng=rng)
        if i % 4 in (0, 3):
            ch = chords[(i // 4) % len(chords)]
            for k, m in enumerate(ch):
                add_tone(L, R, t, beat * 0.75, midi_hz(m), amp=0.11, wave_type='ep', attack=0.01, decay=4.5, pan=-0.3 + 0.2 * k)
        i += 1
        t += beat
    return lowpass_1pole(L, 6500.0), lowpass_1pole(R, 6500.0)


def gen_10_organico() -> tuple[list[float], list[float]]:
    """102 BPM · Percusión Orgánica (clave de madera, golpes afinados y bajo acústico)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(1010)
    eighth = 60.0 / 102.0 / 2.0
    clave_hits = {0, 3, 6, 10, 12}
    bass_seq = {0: 45, 3: 48, 6: 50, 8: 43, 11: 45, 14: 48}
    i = 0
    t = 0.0
    while t < DURACION:
        pos = i % 16
        if pos in (0, 6, 8):
            add_kick(L, R, t, amp=0.56, f_hi=120.0, f_lo=50.0, decay=10.0)
        if pos in clave_hits:
            add_tone(L, R, t, 0.12, 880.0 if pos in (0, 6) else 1046.0, amp=0.18, wave_type='wood', attack=0.002, decay=26.0, pan=0.25 if pos % 2 else -0.25)
        if pos in bass_seq:
            add_tone(L, R, t, eighth * 2.2, midi_hz(bass_seq[pos]), amp=0.25, wave_type='warm', attack=0.008, decay=3.8)
        add_hat(L, R, t, amp=0.06 if pos % 2 == 0 else 0.035, decay=70.0, pan=-0.15 if pos % 2 else 0.15, rng=rng)
        i += 1
        t += eighth
    return L, R


def gen_11_transicion79() -> tuple[list[float], list[float]]:
    """112 BPM · Transición '79 (disco-funk cálido con bajo sincopado y charles abierto)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(1111)
    sixteenth = 60.0 / 112.0 / 4.0
    # Línea de bajo disco-funk en La menor
    bass_pat = {0: 45, 2: 57, 3: 45, 6: 48, 8: 50, 10: 52, 12: 43, 14: 45}
    chord_stabs = {4: [60, 64, 67, 71], 10: [60, 64, 67, 71], 14: [59, 62, 67, 71]}
    i = 0
    t = 0.0
    while t < DURACION:
        pos = i % 16
        if pos % 4 == 0:
            add_kick(L, R, t, amp=0.64, f_hi=150.0, f_lo=50.0, decay=10.5)
        if pos in (4, 12):
            add_snare(L, R, t, amp=0.28, decay=18.0, rng=rng)
        if pos % 4 == 2:
            add_hat(L, R, t, amp=0.14, decay=32.0, pan=0.25, rng=rng)
        elif pos % 2 == 0:
            add_hat(L, R, t, amp=0.07, decay=85.0, pan=-0.2, rng=rng)
        if pos in bass_pat:
            add_tone(L, R, t, sixteenth * 1.9, midi_hz(bass_pat[pos]), amp=0.26, wave_type='pluck', attack=0.004, decay=5.5)
        if pos in chord_stabs:
            for k, m in enumerate(chord_stabs[pos]):
                add_tone(L, R, t, sixteenth * 1.6, midi_hz(m), amp=0.10, wave_type='ep', attack=0.004, decay=10.0, pan=-0.35 + 0.23 * k)
        i += 1
        t += sixteenth
    return lowpass_1pole(L, 6200.0), lowpass_1pole(R, 6200.0)


def gen_12_bruselas94() -> tuple[list[float], list[float]]:
    """124 BPM · Eurodance 94 (órgano house noventero, bajo a octavas y palmada limpia)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(1212)
    eighth = 60.0 / 124.0 / 2.0
    # Progresión house 90s: Fm - Db - Eb - Cm
    chords = [
        (41, [53, 56, 60, 65]),
        (37, [53, 56, 61, 65]),
        (39, [55, 58, 63, 67]),
        (36, [55, 58, 60, 63]),
    ]
    stab_steps = {0, 3, 6}
    i = 0
    t = 0.0
    while t < DURACION:
        bar = (i // 8) % len(chords)
        pos = i % 8
        root, ch = chords[bar]
        if pos % 2 == 0:
            add_kick(L, R, t, amp=0.68, f_hi=155.0, f_lo=48.0, decay=11.0)
            add_tone(L, R, t, eighth * 0.9, midi_hz(root), amp=0.22, wave_type='organ', attack=0.004, decay=7.0)
        else:
            add_hat(L, R, t, amp=0.14, decay=48.0, pan=0.2, rng=rng)
            add_tone(L, R, t, eighth * 0.9, midi_hz(root + 12), amp=0.18, wave_type='organ', attack=0.004, decay=8.0)
        if pos in (2, 6):
            add_snare(L, R, t, amp=0.26, decay=22.0, rng=rng)
        if pos in stab_steps:
            for k, m in enumerate(ch):
                add_tone(L, R, t, eighth * 1.4, midi_hz(m), amp=0.11, wave_type='organ', attack=0.005, decay=6.5, pan=-0.3 + 0.2 * k)
        i += 1
        t += eighth
    return lowpass_1pole(L, 6000.0), lowpass_1pole(R, 6000.0)


def gen_13_camara_cuerdas() -> tuple[list[float], list[float]]:
    """76 BPM · Cámara de Cuerdas (cuerdas cinemáticas y pizzicato de chelo, tono documental)."""
    L, R = [0.0] * N, [0.0] * N
    beat = 60.0 / 76.0
    bar = beat * 4.0
    chords = [
        [45, 52, 57, 60, 64],  # Am
        [41, 48, 53, 57, 60],  # F
        [48, 55, 60, 64, 67],  # C
        [43, 50, 55, 59, 62],  # G
    ]
    pizz_notes = [45, 52, 57, 52, 41, 48, 53, 48, 48, 55, 60, 55, 43, 50, 55, 50]
    for b in range(int(DURACION / bar) + 1):
        t0 = b * bar
        ch = chords[b % len(chords)]
        for k, m in enumerate(ch):
            pan = -0.45 + 0.225 * k
            add_tone(L, R, t0, bar * 1.1, midi_hz(m), amp=0.11, wave_type='strings', attack=0.45, decay=0.45, pan=pan)
        for q in range(4):
            idx = (b * 4 + q) % len(pizz_notes)
            add_tone(L, R, t0 + q * beat, beat * 0.85, midi_hz(pizz_notes[idx]), amp=0.22, wave_type='pluck', attack=0.005, decay=5.0, pan=-0.15)
        add_kick(L, R, t0, amp=0.38, f_hi=82.0, f_lo=44.0, decay=5.5)
    return lowpass_1pole(L, 4200.0), lowpass_1pole(R, 4200.0)


def gen_14_jazz_cafe() -> tuple[list[float], list[float]]:
    """92 BPM · Jazz Nocturno (swing en plato ride, contrabajo caminante y acordes Rhodes)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(1414)
    beat = 60.0 / 92.0
    swing = beat * (2.0 / 3.0)
    # ii - V - I - vi en Do mayor (Dm9 - G13 - Cmaj9 - Am9)
    bars = [
        ([50, 53, 57, 60, 64], [38, 41, 45, 43]),
        ([43, 53, 59, 64, 69], [43, 47, 50, 45]),
        ([48, 52, 55, 59, 62], [36, 40, 43, 47]),
        ([45, 52, 55, 59, 60], [45, 43, 41, 40]),
    ]
    bar_s = beat * 4.0
    for b in range(int(DURACION / bar_s) + 1):
        t0 = b * bar_s
        ch, walk = bars[b % len(bars)]
        # Acorde con comping sincopado
        for hit in (0.0, beat * 1.66):
            for k, m in enumerate(ch):
                add_tone(L, R, t0 + hit + k * 0.015, beat * 1.4, midi_hz(m), amp=0.10, wave_type='ep', attack=0.015, decay=2.2, pan=-0.35 + 0.17 * k)
        for q in range(4):
            tq = t0 + q * beat
            # Contrabajo caminante
            add_tone(L, R, tq, beat * 0.95, midi_hz(walk[q]), amp=0.28, wave_type='pluck', attack=0.008, decay=3.2, pan=-0.1)
            # Ride con patrón de swing
            add_hat(L, R, tq, amp=0.10, decay=38.0, pan=0.3, rng=rng)
            if q in (1, 3):
                add_hat(L, R, tq + swing, amp=0.075, decay=45.0, pan=0.32, rng=rng)
                add_snare(L, R, tq, amp=0.11, decay=32.0, rng=rng)
    return lowpass_1pole(L, 4800.0), lowpass_1pole(R, 4800.0)


def gen_15_bossa_datos() -> tuple[list[float], list[float]]:
    """104 BPM · Bossa Editorial (clave bossa, guitarra pulsada cálida y bajo suave)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(1515)
    eighth = 60.0 / 104.0 / 2.0
    chords = [
        (48, [55, 59, 62, 64]),  # Cmaj9
        (45, [55, 57, 60, 64]),  # Am7
        (50, [53, 57, 60, 64]),  # Dm9
        (43, [53, 59, 62, 64]),  # G13
    ]
    bossa_clave = {0, 3, 6, 10, 12}
    i = 0
    t = 0.0
    while t < DURACION:
        pos = i % 16
        root, ch = chords[(i // 16) % len(chords)]
        if pos in (0, 3, 4, 8, 11, 12):
            add_kick(L, R, t, amp=0.42 if pos in (0, 4, 8, 12) else 0.28, f_hi=95.0, f_lo=48.0, decay=10.0)
        if pos in bossa_clave:
            add_tone(L, R, t, 0.08, 1320.0, amp=0.11, wave_type='wood', attack=0.002, decay=45.0, pan=-0.25)
            for k, m in enumerate(ch):
                add_tone(L, R, t + k * 0.012, eighth * 2.2, midi_hz(m), amp=0.12, wave_type='pluck', attack=0.006, decay=3.6, pan=-0.25 + 0.16 * k)
        if pos in (0, 4, 8, 12):
            bnote = root if pos in (0, 8) else root + 7
            add_tone(L, R, t, eighth * 3.2, midi_hz(bnote), amp=0.24, wave_type='warm', attack=0.01, decay=2.4)
        add_hat(L, R, t, amp=0.055 if pos % 2 == 0 else 0.035, decay=75.0, pan=0.22, rng=rng)
        i += 1
        t += eighth
    return lowpass_1pole(L, 5400.0), lowpass_1pole(R, 5400.0)


def gen_16_dub_techno() -> tuple[list[float], list[float]]:
    """118 BPM · Dub Techno Hipnótico (bombo profundo y acordes menores con eco estéreo)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(1616)
    sixteenth = 60.0 / 118.0 / 4.0
    stab_L, stab_R = [0.0] * N, [0.0] * N
    chord = [50, 53, 57, 60, 64]  # Dm9
    i = 0
    t = 0.0
    while t < DURACION:
        pos = i % 16
        if pos % 4 == 0:
            add_kick(L, R, t, amp=0.66, f_hi=120.0, f_lo=44.0, decay=9.5)
        if pos % 4 == 2:
            add_hat(L, R, t, amp=0.13, decay=48.0, pan=0.25, rng=rng)
        elif pos % 2 == 1:
            add_hat(L, R, t, amp=0.045, decay=90.0, pan=-0.25, rng=rng)
        if pos in (3, 14):
            for k, m in enumerate(chord):
                add_tone(stab_L, stab_R, t, sixteenth * 2.2, midi_hz(m), amp=0.12, wave_type='warm', attack=0.008, decay=8.5, pan=-0.35 + 0.17 * k)
        if pos == 0:
            add_tone(L, R, t, sixteenth * 12.0, midi_hz(38), amp=0.18, wave_type='sine', attack=0.04, decay=1.2)
        i += 1
        t += sixteenth
    stab_L, stab_R = add_stereo_delay(stab_L, stab_R, sixteenth * 3.0, feedback=0.58, mix=0.72)
    for idx in range(N):
        L[idx] += stab_L[idx]
        R[idx] += stab_R[idx]
    return lowpass_1pole(L, 4200.0), lowpass_1pole(R, 4200.0)


def gen_17_chiptune() -> tuple[list[float], list[float]]:
    """132 BPM · Retro 8-Bit / Arcade (arpegios de pulso, bajo triangular y percusión chiptune)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(1717)
    sixteenth = 60.0 / 132.0 / 4.0
    prog = [
        (48, [60, 64, 67, 72]),  # C
        (45, [57, 60, 64, 69]),  # Am
        (41, [53, 57, 60, 65]),  # F
        (43, [55, 59, 62, 67]),  # G
    ]
    i = 0
    t = 0.0
    while t < DURACION:
        root, arp = prog[(i // 16) % len(prog)]
        pos = i % 16
        # Arpegio 8-bit rápido
        note = arp[i % len(arp)]
        add_tone(L, R, t, sixteenth * 0.9, midi_hz(note), amp=0.13, wave_type='pulse', attack=0.002, decay=8.0, pan=0.3 if i % 2 else -0.3)
        if pos % 4 == 0:
            add_kick(L, R, t, amp=0.58, f_hi=175.0, f_lo=55.0, decay=14.0)
        if pos in (4, 12):
            add_snare(L, R, t, amp=0.25, decay=28.0, rng=rng)
        if pos % 2 == 0:
            bnote = root if pos % 4 == 0 else root + 12
            add_tone(L, R, t, sixteenth * 1.8, midi_hz(bnote), amp=0.24, wave_type='tri', attack=0.002, decay=5.0)
        i += 1
        t += sixteenth
    return lowpass_1pole(L, 5800.0), lowpass_1pole(R, 5800.0)


def gen_18_afrobeat() -> tuple[list[float], list[float]]:
    """114 BPM · Afrobeat Groove (polirritmia de campana, bajo vivo y metales cálidos)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(1818)
    sixteenth = 60.0 / 114.0 / 4.0
    bell_pat = {0, 3, 6, 8, 11, 14}
    bass_pat = {0: 45, 3: 45, 6: 48, 8: 50, 10: 48, 13: 43}
    horn_hits = {0: [64, 67, 71], 6: [64, 67, 72], 12: [62, 67, 71]}
    i = 0
    t = 0.0
    while t < DURACION:
        pos = i % 16
        if pos in (0, 6, 10):
            add_kick(L, R, t, amp=0.60, f_hi=135.0, f_lo=50.0, decay=10.5)
        if pos in (4, 12):
            add_snare(L, R, t, amp=0.22, decay=22.0, rng=rng)
        if pos in bell_pat:
            f = 1174.0 if pos in (0, 8) else 987.0
            add_tone(L, R, t, 0.11, f, amp=0.14, wave_type='wood', attack=0.002, decay=28.0, pan=0.3)
        add_hat(L, R, t, amp=0.075 if pos % 2 == 0 else 0.04, decay=80.0, pan=-0.25, rng=rng)
        if pos in bass_pat:
            add_tone(L, R, t, sixteenth * 2.4, midi_hz(bass_pat[pos]), amp=0.26, wave_type='warm', attack=0.006, decay=4.0)
        if pos in horn_hits and (i // 16) % 2 == 0:
            for k, m in enumerate(horn_hits[pos]):
                add_tone(L, R, t, sixteenth * 2.5, midi_hz(m), amp=0.11, wave_type='brass', attack=0.015, decay=4.5, pan=-0.3 + 0.3 * k)
        i += 1
        t += sixteenth
    return lowpass_1pole(L, 5800.0), lowpass_1pole(R, 5800.0)


def gen_19_piano_minimal() -> tuple[list[float], list[float]]:
    """84 BPM · Piano Minimalista (arpegios continuos estilo Glass/Einaudi con pedal grave)."""
    L, R = [0.0] * N, [0.0] * N
    sixteenth = 60.0 / 84.0 / 4.0
    arp_L, arp_R = [0.0] * N, [0.0] * N
    # 4 compases de arpegio fluido en Mi menor
    patterns = [
        (40, [64, 67, 71, 76, 71, 67, 71, 76]),  # Em
        (36, [60, 64, 67, 72, 67, 64, 67, 72]),  # C
        (43, [62, 67, 71, 74, 71, 67, 71, 74]),  # G
        (38, [62, 66, 69, 74, 69, 66, 69, 74]),  # D
    ]
    i = 0
    t = 0.0
    while t < DURACION:
        root, pat = patterns[(i // 16) % len(patterns)]
        note = pat[i % len(pat)]
        pan = -0.35 + 0.7 * ((i % 8) / 7.0)
        add_tone(arp_L, arp_R, t, sixteenth * 3.8, midi_hz(note), amp=0.18, wave_type='ep', attack=0.008, decay=3.2, pan=pan)
        if i % 16 == 0:
            add_tone(L, R, t, sixteenth * 16.5, midi_hz(root), amp=0.18, wave_type='strings', attack=0.25, decay=0.5)
            add_tone(L, R, t, sixteenth * 16.5, midi_hz(root + 12), amp=0.10, wave_type='warm', attack=0.15, decay=0.7)
        i += 1
        t += sixteenth
    arp_L, arp_R = add_stereo_delay(arp_L, arp_R, sixteenth * 3.0, feedback=0.38, mix=0.45)
    for idx in range(N):
        L[idx] += arp_L[idx]
        R[idx] += arp_R[idx]
    return lowpass_1pole(L, 4800.0), lowpass_1pole(R, 4800.0)


def gen_20_uk_garage() -> tuple[list[float], list[float]]:
    """130 BPM · 2-Step / UK Garage (ritmo sincopado actual, sub-bajo y acordes cortados)."""
    L, R = [0.0] * N, [0.0] * N
    rng = random.Random(2020)
    sixteenth = 60.0 / 130.0 / 4.0
    # Patrón 2-step clásico: bombo en 0 y 10, caja en 4 y 12, charles saltarín
    chords = [
        (45, [60, 64, 67, 71]),  # Am7
        (41, [57, 60, 64, 69]),  # Fmaj7
        (43, [59, 62, 67, 71]),  # G6
        (40, [59, 62, 64, 67]),  # Em7
    ]
    i = 0
    t = 0.0
    while t < DURACION:
        pos = i % 16
        root, ch = chords[(i // 16) % len(chords)]
        if pos in (0, 10):
            add_kick(L, R, t, amp=0.66, f_hi=150.0, f_lo=46.0, decay=11.0)
        if pos in (4, 12):
            add_snare(L, R, t, amp=0.26, decay=24.0, rng=rng)
        if pos in (2, 7, 10, 14):
            add_hat(L, R, t, amp=0.12, decay=55.0, pan=0.25 if pos in (2, 10) else -0.25, rng=rng)
        elif pos in (5, 13):
            add_hat(L, R, t, amp=0.06, decay=90.0, pan=0.1, rng=rng)
        if pos in (0, 6, 10):
            add_tone(L, R, t, sixteenth * 3.2, midi_hz(root), amp=0.24, wave_type='sine', attack=0.008, decay=3.5)
        if pos in (0, 3, 11):
            for k, m in enumerate(ch):
                add_tone(L, R, t, sixteenth * 1.8, midi_hz(m), amp=0.11, wave_type='ep', attack=0.004, decay=8.5, pan=-0.35 + 0.23 * k)
        i += 1
        t += sixteenth
    return lowpass_1pole(L, 6200.0), lowpass_1pole(R, 6200.0)


ESTILOS = [
    ('01-tinta-120bpm', 120, 'Pulso Tinta (Clásico)', 'Bombo y charles marca Electosfera con bajo cálido.', gen_01_tinta),
    ('02-teletipo-128bpm', 128, 'Teletipo / Redacción', 'Tic-tac ágil de datos, ideal para gráficas y Congreso.', gen_02_teletipo),
    ('03-hemiciclo-96bpm', 96, 'Hemiciclo Solemne', 'Acordes graves y pulso pausado, tono institucional.', gen_03_hemiciclo),
    ('04-archivo-lofi-88bpm', 88, 'Archivo Lo-Fi', 'Piano eléctrico cálido y ritmo suave, ideal para archivo histórico.', gen_04_archivo_lofi),
    ('05-minimal-data-108bpm', 108, 'Minimal Data', 'Marimba limpia y percusión seca, estilo periodismo de datos.', gen_05_minimal_data),
    ('06-synth80s-116bpm', 116, 'Synthwave 80s', 'Bajo analógico, arpegio retro y caja marcada (aire 1979–1994).', gen_06_synth80s),
    ('07-urgente-136bpm', 136, 'Última Hora', 'Pulso rápido y tenso para avances o noticias rápidas.', gen_07_urgente),
    ('08-documental-80bpm', 80, 'Documental Pausa', 'Colchón cálido y notas espaciadas, tono narrativo.', gen_08_documental),
    ('09-deep-editorial-122bpm', 122, 'Deep Editorial', 'Bombo a negras, charles a contratiempo y acordes modernos.', gen_09_deep_editorial),
    ('10-organico-102bpm', 102, 'Percusión Orgánica', 'Clave de madera, golpes afinados y bajo cálido.', gen_10_organico),
    ('11-transicion79-112bpm', 112, "Transición '79 (Disco-Funk)", 'Bajo funk sincopado, acordes cortos y groove cálido de finales de los 70.', gen_11_transicion79),
    ('12-bruselas94-124bpm', 124, 'Eurodance 94 (Vintage)', 'Órgano house noventero, bajo a octavas y energía 1994.', gen_12_bruselas94),
    ('13-camara-cuerdas-76bpm', 76, 'Cámara de Cuerdas', 'Cuerdas cinemáticas y pizzicato de chelo, tono documental.', gen_13_camara_cuerdas),
    ('14-jazz-cafe-92bpm', 92, 'Jazz Nocturno (Swing)', 'Plato ride con swing, contrabajo caminante y acordes Rhodes.', gen_14_jazz_cafe),
    ('15-bossa-datos-104bpm', 104, 'Bossa Editorial', 'Clave de bossa, guitarra pulsada cálida y bajo ligero.', gen_15_bossa_datos),
    ('16-dub-techno-118bpm', 118, 'Dub Techno Hipnótico', 'Bombo profundo y acordes menores con eco estéreo.', gen_16_dub_techno),
    ('17-chiptune-132bpm', 132, 'Retro 8-Bit / Arcade', 'Arpegios de onda de pulso y bajo triangular, muy llamativo.', gen_17_chiptune),
    ('18-afrobeat-114bpm', 114, 'Afrobeat Groove', 'Polirritmia de campana, bajo vivo y acentos de metales cálidos.', gen_18_afrobeat),
    ('19-piano-minimal-84bpm', 84, 'Piano Minimalista', 'Arpegios continuos de piano con eco suave y pedal de cuerdas.', gen_19_piano_minimal),
    ('20-uk-garage-130bpm', 130, '2-Step / UK Garage', 'Ritmo sincopado actual, sub-bajo limpio y acordes cortados.', gen_20_uk_garage),
]


def guardar_mp3(L: list[float], R: list[float], destino: Path) -> None:
    # Aplica entrada/salida suave y normaliza a pico 0.88 para evitar saturación.
    peak = 1e-9
    for i in range(N):
        g = env_fade(i, N)
        L[i] *= g
        R[i] *= g
        peak = max(peak, abs(L[i]), abs(R[i]))
    escala = 0.88 / peak
    interleaved = array.array('h')
    for i in range(N):
        interleaved.append(max(-32767, min(32767, int(L[i] * escala * 32767))))
        interleaved.append(max(-32767, min(32767, int(R[i] * escala * 32767))))

    with tempfile.TemporaryDirectory() as tmp:
        wav_path = Path(tmp) / 'track.wav'
        with wave.open(str(wav_path), 'wb') as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(interleaved.tobytes())
        subprocess.run([
            'ffmpeg', '-y', '-loglevel', 'error',
            '-i', str(wav_path),
            '-c:a', 'libmp3lame', '-b:a', '192k', '-ar', str(SR),
            str(destino),
        ], check=True)


import sys


def main() -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    filtros = set(sys.argv[1:])
    lineas = [
        '# Pistas de fondo para reels (14 s)',
        '',
        '| Archivo | BPM | Estilo | Descripción |',
        '|---|---:|---|---|',
    ]
    for slug, bpm, nombre, desc, fn in ESTILOS:
        destino = SALIDA / f'{slug}.mp3'
        if not filtros or slug in filtros or slug[:2] in filtros:
            L, R = fn()
            guardar_mp3(L, R, destino)
            print(destino.relative_to(RAIZ))
        lineas.append(f'| `{destino.name}` | {bpm} | {nombre} | {desc} |')
    readme = SALIDA / 'README.md'
    readme.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
    print(readme.relative_to(RAIZ))


if __name__ == '__main__':
    main()
