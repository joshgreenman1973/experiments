#!/bin/bash
ffmpeg -y -loglevel error -framerate 24 -i $WS_WORK/fr/%05d.jpg -i $WS_WORK/data/mix.wav -c:v libx264 -preset slow -crf ${CRF:-21} -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 160k -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -movflags +faststart -shortest ../windowsill.mp4
