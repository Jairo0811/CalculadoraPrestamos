#!/usr/bin/env bash
# Une las escenas, añade la música (y la locución si existe) y produce el MP4 final.
# Uso: bash scripts/assemble.sh            (desde trailer/)
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=output/LoanCalcRD-Web-Mobile-Trailer-9x16.mp4
mkdir -p output build

# 1) Vídeo: concatenación sin recodificar
printf "file 'scenes/scene%d.mp4'\n" 1 2 3 4 5 > build/scenes.txt
ffmpeg -y -hide_banner -loglevel error -f concat -safe 0 -i build/scenes.txt -c copy build/video.mp4

# 2) Audio: música (+ locución opcional en assets/voice/narration.wav), sonoridad -14 LUFS
if [ -f assets/voice/narration.wav ]; then
  ffmpeg -y -hide_banner -loglevel error -i build/music.wav -i assets/voice/narration.wav -filter_complex \
    "[1:a]adelay=1000|1000,aformat=channel_layouts=stereo,volume=1.6[v];[0:a][v]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=300[m];[m][v]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[a]" \
    -map "[a]" -t 10 -ar 48000 build/mix.wav
else
  ffmpeg -y -hide_banner -loglevel error -i build/music.wav -af loudnorm=I=-14:TP=-1.5:LRA=9 -t 10 -ar 48000 build/mix.wav
fi

# 3) Multiplexado final: vídeo copiado, audio AAC
ffmpeg -y -hide_banner -loglevel error -i build/video.mp4 -i build/mix.wav -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "${OUT%.mp4}.part.mp4"
mv "${OUT%.mp4}.part.mp4" "$OUT"
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact "$OUT"
