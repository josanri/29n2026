"""Reetiqueta los hablantes de una transcripción de WhisperX agrupando la voz de cada frase.

Úselo cuando la diarización de WhisperX junta a dos hablantes en una etiqueta (pasa en los cara a cara).

Uso:
  python scripts/debate_voces.py <transcripcion.json> <audio.wav> --clusters 6 [--from 600 --to 9000] [--out salida.json]
  python scripts/debate_voces.py <transcripcion.json> <audio.wav> --clusters 6 --refine "0,3;1,4;2"

1. Calcula la voz de cada frase de más de 1,5 s (embeddings de pyannote, el modelo que usa WhisperX) y las agrupa
   con k-means en `--clusters` grupos. Pruebe con 2 o 3 más que los hablantes reales: el ruido y la publicidad
   forman sus grupos.
2. Escribe `--out` (por defecto `<transcripcion>.voces.json`) con las etiquetas SPEAKER_00… nuevas. Las frases
   cortas toman la etiqueta de la frase anterior. Muestra el tiempo y tres frases de cada grupo, para asignar
   cada etiqueta a un hablante en `diarization` de la configuración.
3. Con `--refine`, se unen grupos que son el mismo hablante y se reasigna cada frase al hablante de voz más
   cercana. `"0,3;1,4;2"` son tres hablantes (SPEAKER_00, 01 y 02): el primero une los grupos 0 y 3. Sirve para
   vaciar un grupo mezclado (el 3 de este ejemplo) cuando los demás son claros. Se ejecuta de nuevo con los grupos
   que se vieron en la primera pasada (k-means da siempre los mismos).
4. Los grupos mezclados (un moderador con un candidato) se corrigen con `overrides` o en el editor.

`--from` y `--to` (segundos) limitan el cálculo al debate, sin la presentación ni la tertulia de después; fuera de
ese rango las frases quedan en el último grupo, que se puede omitir con `"omitir"`.
Necesita el token de Hugging Face en la variable HF_TOKEN y TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1.
"""

from __future__ import annotations

import argparse
import json
import os
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
from pyannote.audio import Inference, Model
from pyannote.core import Segment
from sklearn.cluster import KMeans

MIN_SECONDS = 1.5
SAMPLES = 3


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("transcript", type=Path)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--clusters", type=int, required=True)
    parser.add_argument("--from", dest="start", type=float, default=0.0)
    parser.add_argument("--to", dest="end", type=float, default=float("inf"))
    parser.add_argument("--refine", help='Grupos por hablante, por ejemplo "0,3;1,4;2".')
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    data = json.loads(args.transcript.read_text(encoding="utf-8"))
    segments = data["segments"]
    model = Model.from_pretrained("pyannote/wespeaker-voxceleb-resnet34-LM", use_auth_token=os.environ["HF_TOKEN"])
    inference = Inference(model, window="whole", device=torch.device("cuda" if torch.cuda.is_available() else "cpu"))

    indexes, vectors = [], []
    for index, segment in enumerate(segments):
        if segment["end"] - segment["start"] < MIN_SECONDS or segment["start"] < args.start or segment["end"] > args.end:
            continue
        try:
            vector = inference.crop(str(args.audio), Segment(segment["start"], segment["end"]))
        except Exception:  # noqa: BLE001 - a segment with a bad range is skipped
            continue
        indexes.append(index)
        vectors.append(vector / np.linalg.norm(vector))
    labels = KMeans(args.clusters, n_init=30, random_state=0).fit_predict(np.array(vectors))
    clusters = args.clusters
    if args.refine:
        groups = [[int(item) for item in group.split(",")] for group in args.refine.split(";")]
        matrix = np.array(vectors)
        centroids = []
        for group in groups:
            centroid = matrix[np.isin(labels, group)].mean(axis=0)
            centroids.append(centroid / np.linalg.norm(centroid))
        labels = (matrix @ np.array(centroids).T).argmax(axis=1)
        clusters = len(groups)
    by_index = dict(zip(indexes, (int(label) for label in labels)))

    outside = clusters  # the label of the segments outside the range
    previous = outside
    seconds: dict[int, float] = defaultdict(float)
    examples: dict[int, list[str]] = defaultdict(list)
    for index, segment in enumerate(segments):
        inside = args.start <= segment["start"] and segment["end"] <= args.end
        previous = by_index.get(index, previous if inside else outside)
        label = f"SPEAKER_{previous:02d}"
        segment["speaker"] = label
        for word in segment.get("words", []):
            word["speaker"] = label
        seconds[previous] += segment["end"] - segment["start"]
        if index in by_index and len(examples[previous]) < SAMPLES and len(segment["text"]) > 60:
            examples[previous].append(segment["text"].strip()[:120])

    out = args.out or args.transcript.with_suffix(".voces.json")
    out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    for label in sorted(seconds, key=lambda key: -seconds[key]):
        name = "(fuera del rango)" if label == outside else f"SPEAKER_{label:02d}"
        print(f"{name}  {seconds[label] / 60:5.1f} min")
        for text in examples[label]:
            print(f"    «{text}»")
    print(f"\nEscrito: {out}")


if __name__ == "__main__":
    main()
