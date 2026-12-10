#!/bin/sh
# Usage: mix_voice.sh voice.wav RENDER_DIR OUT.mp4  (RENDER_DIR from build_story_video.py)
V=$1; R=$2; O=$3; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$R/story_silent.mp4")
ffmpeg -loglevel error -y -i "$V" -i "$R/bgm.wav" -filter_complex "[0]loudnorm=I=-15:TP=-1.5,apad,asplit=2[v][sc];[1]volume=0.4[m];[m][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];[duck][v]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]" -map "[a]" -c:a aac -b:a 192k "$R/mix.m4a"
ffmpeg -loglevel error -y -i "$R/story_silent.mp4" -i "$R/mix.m4a" -map 0:v -map 1:a -c:v copy -c:a copy -t "$D" "$O"
