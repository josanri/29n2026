#!/usr/bin/env bash
# Descarga un vídeo de YouTube, lo pasa a WAV de 16 kHz y lo transcribe con WhisperX (con diarización).
# Uso: bash scripts/debate_descarga.sh <carpeta> <id de YouTube> [min_hablantes] [max_hablantes]
# Deja `debate.mp4`, `debate.wav` y `debate.json` en la carpeta. El token de Hugging Face está en el archivo `token`.
# Con el yt-dlp 2025.10.14 solo funciona el cliente `android`; el formato 18 es el de reserva.
set -u
dir="$1"; id="$2"; min="${3:-3}"; max="${4:-5}"
root="$(cd "$(dirname "$0")/.." && pwd)"
export PATH="$PATH:/c/Users/Usuario/AppData/Local/Packages/PythonSoftwareFoundation.Python.3.9_qbz5n2kfra8p0/LocalCache/local-packages/Python39/Scripts"
export TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1 PYTHONIOENCODING=utf-8
export HF_TOKEN="$(sed 's/^WHISPER_TOKEN=//' "$root/token" | tr -d '\r\n')"
mkdir -p "$dir"; cd "$dir"
for attempt in 1 2 3; do
  yt-dlp --extractor-args "youtube:player_client=android" -f "18/bestaudio/best" -o "debate.%(ext)s" "https://www.youtube.com/watch?v=$id" > dl.log 2>&1
  ls debate.mp4 debate.m4a debate.webm >/dev/null 2>&1 && break
  sleep 20
done
src="$(ls debate.mp4 debate.m4a debate.webm 2>/dev/null | head -1)"
[ -n "$src" ] || { echo "No se pudo descargar $id" >&2; exit 1; }
ffmpeg -y -loglevel error -i "$src" -ac 1 -ar 16000 debate.wav
python -m whisperx debate.wav --model large-v3 --language es --diarize --hf_token "$HF_TOKEN" \
  --min_speakers "$min" --max_speakers "$max" --compute_type float16 --output_format json --output_dir . > whisperx.log 2>&1
ls debate.json
