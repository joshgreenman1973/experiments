#!/bin/bash
# two encodes. master (1080p): for keeping, not in the repo. web (720p): sits beside the page, under 32 MB.
# The fire is grainy, and grain is all a small file can see, so it is softened there and nowhere else.
A="-c:a aac -ar 48000 -af loudnorm=I=-16:TP=-1.5:LRA=11"
I="-framerate 24 -i $WS_WORK/fr/%05d.jpg -i $WS_WORK/data/mix.wav"
F="between(t,0,12)+between(t,127,148.4)"
L=$WS_WORK/encode.log; :>$L
m(){ ffmpeg -y -loglevel error $I -vf "gblur=sigma=.8:enable='$F'" -c:v libx264 -preset medium -crf 21 -maxrate 7M -bufsize 14M -pix_fmt yuv420p $A -b:a 192k -movflags +faststart -shortest $WS_WORK/windowsill-master.mp4; }
h(){ local V="-c:v libx264 -preset slow -b:v 1370k -maxrate 4M -bufsize 8M -pix_fmt yuv420p -passlogfile $WS_WORK/pass" G="gblur=sigma=2.2:enable='$F',scale=1280:720:flags=lanczos,hqdn3d=1.5:1:4:3"
 ffmpeg -y -loglevel error $I -vf "$G" $V -pass 1 -an -f mp4 /dev/null && ffmpeg -y -loglevel error $I -vf "$G" $V -pass 2 $A -b:a 128k -movflags +faststart -shortest ../windowsill.mp4; }
m 2>>$L; h 2>>$L; cat $L
