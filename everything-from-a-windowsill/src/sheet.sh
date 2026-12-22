#!/bin/bash
# sheet.sh name s... : renders stills in 2 parallel processes and tiles them
S=$WS_WORK; n=$1; shift; rm -f $S/st/${n}_*; a=(); b=(); i=0; for x in "$@"; do ((i++%2)) && b+=("$x") || a+=("$x"); done
node stills.js $S/st/$n ${WH:-960x540} "${a[@]}" 2>&1 | grep -v ReadPixels & [ ${#b[@]} -gt 0 ] && node stills.js $S/st/$n ${WH:-960x540} "${b[@]}" 2>&1 | grep -v ReadPixels & wait
f=(); for x in "$@"; do o=${x#*@}; [ "$o" = "$x" ] && f+=("$S/st/${n}_$x.png") || f+=("$S/st/${n}_${x%%@*}x.png"); done
python3 - "$S/st/$n.jpg" "${f[@]}" <<'P'
import sys,os;from PIL import Image,ImageDraw
fs=[f for f in sys.argv[2:] if os.path.exists(f)];c=2 if len(fs)<9 else 3;ims=[Image.open(f).convert('RGB') for f in fs];w=880 if c==2 else 640;h=w*9//16
o=Image.new('RGB',(w*c,h*((len(fs)+c-1)//c)))
for i,(f,m) in enumerate(zip(fs,ims)):
    m=m.resize((w,h));ImageDraw.Draw(m).text((8,8),f.split('_')[-1][:-4],fill=(255,255,255));o.paste(m,(i%c*w,i//c*h))
o.save(sys.argv[1],quality=88)
P
