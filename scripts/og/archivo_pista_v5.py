"""Mezcla de og_archivo_reel con los efectos sincronizados al fotograma de cada cambio."""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sonidos_reels as sr

PISTA = Path(sys.argv[1])
timeline = json.loads(sys.argv[2])
PULSO = 60 / timeline['bpm']
PULSOS = timeline['cuts'][-1]
DURACION = PULSOS * PULSO
CORTES = timeline['cuts'][1:-1]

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
    # Golpe final y acorde largo.
    final = (PULSOS - 2) * PULSO
    for i, nota in enumerate(ACORDES[0]):
        sr.add_tone(L, R, final, PULSO * 2, sr.midi_hz(nota), amp=0.1, wave_type='strings', attack=0.01, decay=1.2, pan=(i - 1) * 0.4)
    L, R = sr.add_stereo_delay(L, R, PULSO * 0.75, feedback=0.3, mix=0.25)
    # Efectos secos, después del eco musical, para no duplicar los cambios.
    for beat in CORTES + timeline['flips']:
        scene = beat in CORTES
        fps = timeline['fps']
        t = math.floor(beat * PULSO * fps + 0.5) / fps
        rise, tail, gain = (0.135, 0.32, 0.23) if scene else (0.105, 0.17, 0.15)
        add_ruido(L, R, t - rise, rise, gain, True, rng)
        add_ruido(L, R, t, tail, gain, False, rng)
    sr.guardar_mp3(L, R, PISTA)


if __name__ == '__main__':
    pista()
