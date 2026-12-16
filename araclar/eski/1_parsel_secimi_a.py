import json,pickle,collections,re
from shapely.geometry import Polygon,Point
from shapely.strtree import STRtree
from shapely.ops import unary_union
P,TX=pickle.load(open('parsel.pkl','rb')); G=pickle.load(open('lines.pkl','rb'))
U=unary_union(G)
# tekrarları ayıkla (iki referans dosyasında aynı parsel)
P=[p for p in P if p['g'].area>1]
tree=STRtree([p['g'] for p in P]); drop=set()
for i,p in enumerate(P):
  if i in drop: continue
  for j in tree.query(p['g']):
    if j>i and j not in drop:
      q=P[j]['g']
      if abs(q.area-p['g'].area)<0.01*p['g'].area and p['g'].intersection(q).area>0.98*p['g'].area: drop.add(j)
P=[p for i,p in enumerate(P) if i not in drop]; print('parsel',len(P),'tekrar',len(drop))
tree=STRtree([p['g'] for p in P])
# ada/parsel etiketi
tp=[Point(c) for _,_,c in TX]
for p in P: p['lab']=''
for (ref,t,c),pt in zip(TX,tp):
  for j in tree.query(pt):
    if P[j]['g'].contains(pt) and not P[j]['lab']: P[j]['lab']=t
# mahalle
ms=json.load(open('/mnt/user-data/uploads/ma/_izgaz_metraj/mahsinir.json',encoding='utf-8-sig'))['elemanlar']
mp=[]
for e in ms:
  if e['level'] in('BEL_MAH_SıNıRı','KÖY_SıNıRı') and e['tip'] in('Shape','ComplexShape') and len(e.get('noktalar',[]))>=4:
    mp.append(Polygon([q[:2] for q in e['noktalar']]).buffer(0))
mn=json.load(open('/mnt/user-data/uploads/ma/_izgaz_metraj/mahadi.json',encoding='utf-8-sig'))['elemanlar']
mt=STRtree(mp); name={}
for e in mn:
  pt=Point(e['konum'][:2]); t=e['metin'].strip().strip('()')
  for j in mt.query(pt):
    if mp[j].contains(pt): name.setdefault(j,t)
print('mahalle poligon',len(mp),'adlı',len(name))
LBL=[(e['metin'].strip().strip('()'),Point(e['konum'][:2])) for e in mn]
for j,pg in enumerate(mp):
  if j not in name:
    t,q=min(LBL,key=lambda x:pg.distance(x[1])); name[j]=t+' *'
def mah(pt):
  for j in mt.query(pt):
    if mp[j].contains(pt): return name[j]
  t,q=min(LBL,key=lambda x:pt.distance(x[1])); return t+' *'
for p in P:
  c=p['g'].representative_point(); p['mah']=mah(c); p['ilce']='KANDIRA' if p['ref']=='KANDIRA.DGN' else 'İZMİT'
  p['d']=p['g'].distance(U)
res={}
for B in (30,50,100):
  sel=[p for p in P if p['d']<=B]
  agg=collections.defaultdict(lambda:[0,0.0])
  for p in sel: a=agg[(p['ilce'],p['mah'])]; a[0]+=1; a[1]+=p['g'].area
  res[B]=agg
  print(B,len(sel),round(sum(p['g'].area for p in sel)/1e4,1),'ha')
for k,v in sorted(res[30].items()): print(k,v[0],round(v[1]/1e4,2))
res={B:{k:list(v) for k,v in a.items()} for B,a in res.items()}
for p in P: p['g']=p['g'].wkb
pickle.dump((P,res),open('sel.pkl','wb'))
