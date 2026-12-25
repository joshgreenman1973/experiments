# script and voice for the second film, "If the Earth Were a Marble"
from common import *; import sherpa_onnx, soundfile as sf, json, sys
L=[
"Put the Earth on a windowsill, and shrink it until it's a marble, just over half an inch wide.",
"At that size the moon is a peppercorn, a foot and a half away.",
"The sun is two blocks up the avenue, and about as tall as a person.",
"Light shrinks too. It crawls, a little over a foot a second, and needs eight minutes to come down the avenue. The cat could outrun it.",
"Jupiter is about half a mile off. Neptune, the last planet, is a little over three.",
"Voyager One has been flying since 1977. It's nineteen miles from the window.",
"For the next star, go all the way around the real Earth, and then another forty-five hundred miles.",
"The middle of our galaxy is twice as far as the real sun.",
"Andromeda, the nearest big galaxy, is farther out than Voyager One really is.",
"And the oldest light we can see set out from a place that is now fifty-four light-years away, with the Earth still a marble.",
"Now keep the marble, and line things up beside it.",
"Ceres, the biggest thing in the asteroid belt, is a poppy seed. The moon is that peppercorn. Mars is a pea.",
"A neutron star can outweigh the sun. Here it's a speck, narrower than a hair.",
"Neptune is a plum. Jupiter is a cantaloupe, eleven Earths across.",
"The sun is five foot four. It has room for more than a million Earths, and it won't fit through the window.",
"Arcturus, an orange star you can see without a telescope, is twice as tall as her building.",
"Betelgeuse, the red star in Orion's shoulder, is roughly three Empire State Buildings high.",
"The black hole in the galaxy M 87 is about twenty-eight miles wide. It would cover most of the city.",
"And the Milky Way, set down around the real sun, would reach out past Mars.",
"The Earth is still a marble on a windowsill.",
"And the cat has noticed it."]
if __name__=='__main__':
    m=DL+'x_kokoro/kokoro-en-v0_19/' if len(sys.argv)<2 else sys.argv[1]+'/'
    t=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=m+'model.onnx',voices=m+'voices.bin',tokens=m+'tokens.txt',data_dir=m+'espeak-ng-data'),num_threads=4)))
    os.makedirs(OUT+'vo2',exist_ok=True); d=[]
    for i,s in enumerate(L):
        a=t.generate(s,sid=6,speed=.88); w=np.array(a.samples); k=np.where(np.abs(w)>.01)[0]; w=w[max(0,k[0]-600):k[-1]+2400]; sf.write(OUT+f'vo2/{i:02d}.wav',w,a.sample_rate); d.append(round(len(w)/a.sample_rate,2))
    json.dump(dict(text=[x.replace('Voyager One','Voyager 1').replace('M 87','M87') for x in L],dur=d),open(OUT+'vo2/vo.json','w'),indent=1); print(d,sum(d))
