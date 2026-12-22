#!/bin/bash
# master: high quality, stays out of the repo. web: small enough to publish beside the page.
A="-c:a aac -ar 48000 -af loudnorm=I=-16:TP=-1.5:LRA=11"
I="-framerate 24 -i $WS_WORK/fr/%05d.jpg -i $WS_WORK/data/mix.wav"
ffmpeg -y -loglevel error $I -c:v libx264 -preset medium -crf 20 -maxrate 9M -bufsize 18M -pix_fmt yuv420p $A -b:a 192k -movflags +faststart -shortest $WS_WORK/windowsill-master.mp4 &
V="-vf hqdn3d=2:1.5:5:4 -c:v libx264 -preset slow -b:v ${BV:-1380k} -maxrate 5M -bufsize 10M -pix_fmt yuv420p -passlogfile $WS_WORK/pass"
ffmpeg -y -loglevel error $I $V -pass 1 -an -f mp4 /dev/null && ffmpeg -y -loglevel error $I $V -pass 2 $A -b:a 128k -movflags +faststart -shortest ../windowsill.mp4
wait
