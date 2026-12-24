# fills index.html with the camera curve, place names and captions
from common import *; import json,re
f=json.load(open(OUT+'frames.json'))['frames']; T=[round(x[1],2) for x in f[::6]]
P=re.search(r'PLACES=(\[\[.*?\]\]);',open('overlay.js').read()).group(1)
h=open('../index.src.html').read().replace('/*T*/',json.dumps(T,separators=(',',':'))).replace('/*P*/',P).replace('/*V*/',json.dumps(open(OUT+'captions.vtt').read())).replace('/*V2*/',json.dumps(open(OUT+'captions2.vtt').read()))
open('../index.html','w').write(h); print(len(h))
