#!/bin/bash
# the second film: a 1080p master (kept out of the repo) and the 720p file the page uses
cd "$(dirname "$0")"; A="-c:a aac -ar 48000 -af loudnorm=I=-16:TP=-1.5:LRA=11"; I="-framerate 24 -i $WS_WORK/fr2/%05d.jpg -i $WS_WORK/data/mix2.wav"
ffmpeg -y -loglevel error $I -c:v libx264 -preset medium -crf 20 -maxrate 9M -bufsize 18M -pix_fmt yuv420p $A -b:a 192k -movflags +faststart -shortest $WS_WORK/marble-master.mp4 &
G="scale=1280:720:flags=lanczos,hqdn3d=1:1:3:3"; V="-c:v libx264 -preset slow -b:v 1330k -maxrate 4M -bufsize 8M -pix_fmt yuv420p -passlogfile $WS_WORK/pass2"
ffmpeg -y -loglevel error $I -vf "$G" $V -pass 1 -an -f mp4 /dev/null && ffmpeg -y -loglevel error $I -vf "$G" $V -pass 2 $A -b:a 128k -movflags +faststart -shortest ../marble.mp4
ffmpeg -y -loglevel error -i $WS_WORK/fr2/02904.jpg -vf scale=1280:-1 -q:v 3 ../marble.jpg; wait
