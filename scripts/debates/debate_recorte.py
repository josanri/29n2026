"""Recorta una grabación y su transcripción al debate, para que los tiempos empiecen en 0.

Uso: python scripts/debate_recorte.py <transcripcion.json> <audio.wav> --from 585 --to 6670

Escribe `<transcripcion>.cut.json` y `<audio>.cut.wav` al lado de los originales. Quita lo que hay antes de
`--from` (presentación, reportajes) y después de `--to` (tertulia). Pase al resto de scripts los archivos `.cut`.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("transcript", type=Path)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--from", dest="start", type=float, required=True)
    parser.add_argument("--to", dest="end", type=float, required=True)
    args = parser.parse_args()

    data = json.loads(args.transcript.read_text(encoding="utf-8"))
    kept = []
    for segment in data["segments"]:
        if segment["end"] <= args.start or segment["start"] >= args.end:
            continue
        for holder in [segment, *segment.get("words", [])]:
            for key in ("start", "end"):
                if key in holder:
                    holder[key] = round(max(0.0, holder[key] - args.start), 3)
        kept.append(segment)
    data["segments"] = kept
    out_json = args.transcript.with_suffix(".cut.json")
    out_json.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    out_audio = args.audio.with_suffix(".cut.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(args.start), "-to", str(args.end), "-i", str(args.audio), "-c", "copy", str(out_audio)],
        check=True,
    )
    print(f"{len(kept)} segmentos -> {out_json}\nAudio -> {out_audio}")


if __name__ == "__main__":
    main()
