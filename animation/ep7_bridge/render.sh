#!/bin/bash
# ./render.sh out.mp4 : composite every frame on 4 cores, add sound, encode
set -e; cd "$(dirname "$0")"; . ../v/bin/activate 2>/dev/null || true
python comp.py timing; python sound.py a.wav; rm -rf fr; N=$(python -c "import json;print(int(json.load(open('timing.json'))['dur']*24))")
Q=60; seq 0 $Q $((N-1)) | xargs -P 4 -I{} sh -c 'e=$(({}+'$Q')); [ $e -gt '$N' ] && e='$N'; python comp.py fr {} $e'
ffmpeg -v error -y -framerate 24 -i fr/%05d.jpg -i a.wav -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p" -af loudnorm=I=-15:TP=-1.5:LRA=14,alimiter=limit=0.8:level=0,aresample=48000 -c:v libx264 -preset medium -crf 20 -maxrate 10M -bufsize 20M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart -shortest "$1"
ffmpeg -v error -y -i "$1" -vf scale=1280:-2 -c:v libx264 -preset fast -crf 26 -maxrate 700k -bufsize 1400k -c:a aac -b:a 128k -movflags +faststart "${1%.mp4}_phone_preview.mp4"
