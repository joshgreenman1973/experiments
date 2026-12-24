"""Assembles index.html from page.html, method.html, app.js and the derived data. Usage: python3 build.py <folder with page_data.json, absdb.json>"""
import json,re,sys,os,html
H=os.path.dirname(os.path.abspath(__file__)); S=sys.argv[1]
rd=lambda f:open(os.path.join(H,f),encoding='utf-8').read()
d=json.load(open(S+'/page_data.json',encoding='utf-8')); A=json.load(open(S+'/papers.json')); P=d['planets']; m=d['meta']
W=dict(temp=25,rock=25,air=20,sure=15,reach=15)
tot=lambda p:sum(W[k]*p['sc'][k] for k in W)
k452=next(p for p in d['next'] if p['n']=='Kepler-452 b')
rank452=1+sum(tot(p)*p['dock']>tot(k452) for p in P)
n2=lambda i:str(i)+('th' if 10<i%100<14 else {1:'st',2:'nd',3:'rd'}.get(i%10,'th'))
page=rd('page.html').replace('{{METHOD}}',rd('method.html'))
join=lambda L:', '.join(L[:-1])+' and '+L[-1]
ids=set(re.findall(r'arxiv\.org/abs/(\d{4}\.\d{4,5})',page+rd('app.js')+' '.join(q['why']+q['doubt'] for q in P)))
miss=[i for i in ids if i not in A]; assert not miss,miss
def tidy(t):
    t=re.sub(r'\\(mathrm|rm|textit|texttt|it|bf)\b','',t); t=t.replace('$','').replace('{','').replace('}','').replace('\\oplus','⊕').replace('_⊕','⊕').replace('\\,',' ').replace('~',' ').replace('\\mu','μ').replace('--','–').replace('\\','')
    return html.escape(re.sub(r'\s+',' ',t).strip(' .'),quote=False)
L=sorted(ids,key=lambda i:(A[i]['y'],i))
plist=''.join('<li>%s, %s. <a href="https://arxiv.org/abs/%s">%s</a></li>'%(html.escape(A[i]['a'].replace('Mascareño','Suárez Mascareño')),A[i]['y'],i,tidy(A[i]['t'])) for i in L)
neither=join([p['n'] for p in P if not p['bohl'] and p['hwc'] not in('1','2')])
rep={'TOTAL':f"{m['total']:,}",'SMALL':f"{m['small']:,}",'PAPERS':str(len(ids)),'NPAPERS':str(len(ids)),'PAPERLIST':plist,'NEITHER':neither,
 'ABOVE_LTT':str(sum(p['X']>m['X']['LTT 1445 A b'] for p in P)),'K452':n2(rank452),'FLUXDIFF':join([x[0] for x in d['fluxdiff']]),
 'POOL':str(50+len(d['next'])),'POOLW':{57:'Fifty-seven'}[50+len(d['next'])],'TAUF':n2(51+[p['n'] for p in d['next']].index('tau Cet f')),
 'DATA':json.dumps(d,separators=(',',':'),ensure_ascii=False).replace('</','<\\/'),'SCRIPT':rd('app.js')}
nb=lambda t:re.sub(r'(?<![\w#/.-])([Pp]lanets?|[A-Z][A-Za-z0-9-]* ?[A-Z]?[a-z]*-?\d[\w-]*(?: [ABC])?) ([b-h])(?=[\s,.;:’<)])','\\1\u00a0\\2',t)
page=nb(page)
for p in P:
    for k in('why','doubt','tag'): p[k]=nb(p[k])
rep['DATA']=json.dumps(d,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
for k,v in rep.items(): page=page.replace('{{'+k+'}}',v)
assert '{{' not in page.split('<script id="data"')[0]
open(os.path.join(H,'..','index.html'),'w',encoding='utf-8').write(page)
print(len(page),'bytes',len(ids),'papers; Kepler-452 b undocked rank',rank452,'| fluxdiff',d['fluxdiff'],'| above LTT',rep['ABOVE_LTT'])
