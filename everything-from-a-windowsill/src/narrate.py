from common import *; import sherpa_onnx, soundfile as sf, json, sys
L=[
"Start somewhere very small, and very crowded. I'm not going to tell you where.",
"This is the inside of a proton. Quarks, and the glue that holds them.",
"Fifty-six particles, packed tight, make the heart of one iron atom. It took a dying star to forge it.",
"And then, almost nothing. If that heart were a marble, the edge of the atom would be five city blocks across.",
"The iron sits in a ring. The ring sits in a protein. And the protein has one job: pick up oxygen, and let it go.",
"Well over a hundred million of them crowd into a single red blood cell.",
"The cell slides through a vessel. The vessel feeds the back of an eye.",
"And the eye belongs to a cat.",
"She lives on the fifth floor. She is watching the snow.",
"So is everyone else. Eight and a half million people, and nobody has counted the cats.",
"From here you can't see her window. But it's still there, dead center.",
"Every window that anyone has ever looked out of was down there. Or it left from there.",
"Light gets to the moon in a little over a second. To the sun, in eight minutes.",
"The farthest thing we ever threw is out here. Forty-nine years of falling, and light covers it in a day.",
"Then nothing again. Four years of nothing, at the speed of light, to the next star.",
"A few hundred billion suns. The iron in that cat was made by stars like these, before ours was born.",
"Now every speck is a galaxy. And the farther out we go, the older the light.",
"Until you reach the oldest light there is. It's a wall. The whole universe, glowing like the inside of a furnace.",
"Behind it, in the first instant, there were no atoms yet. Just quarks and glue, running loose, everywhere at once.",
"You've been here before.",
"It's inside the cat."]
m=DL+'x_kokoro/kokoro-en-v0_19/'
t=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=m+'model.onnx',voices=m+'voices.bin',tokens=m+'tokens.txt',data_dir=m+'espeak-ng-data'),num_threads=4)))
os.makedirs(OUT+'vo',exist_ok=True); sid=int(os.environ.get('SID','6')); d=[]
for i,s in enumerate(L):
    a=t.generate(s,sid=sid,speed=.88); w=np.array(a.samples); k=np.where(np.abs(w)>.01)[0]; w=w[max(0,k[0]-600):k[-1]+2400]; sf.write(OUT+f'vo/{i:02d}.wav',w,a.sample_rate); d.append(round(len(w)/a.sample_rate,2))
json.dump(dict(text=L,dur=d),open(OUT+'vo/vo.json','w'),indent=1); print(a.sample_rate,d,sum(d))
