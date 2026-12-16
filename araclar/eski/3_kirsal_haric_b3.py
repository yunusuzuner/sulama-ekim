import json,glob,pickle,collections
from shapely.geometry import Polygon,Point
from shapely.strtree import STRtree
E={}
for f in glob.glob('pt/*.json')+glob.glob('pt2/*.json'):
  for e in json.load(open(f,encoding='utf-8-sig'))['elemanlar']: E[(e['referans'],e['id'])]=e
TX0=E
E={}
for f in glob.glob('pt3/*.json'):
  for e in json.load(open(f,encoding='utf-8-sig'))['elemanlar']: E[(e['referans'],e['id'])]=e
sh=[e for e in E.values() if e['tip']=='Shape']; E=TX0; TX=[(t['referans'],t['metin'],t['konum'][:2]) for t in E.values() if t['tip']=='Text']
pg=pickle.load(open('sa_poly.pkl','rb'))
P=[]
for e in sh:
  g=Polygon([p[:2] for p in e['noktalar']])
  if not g.is_valid: g=g.buffer(0)
  if g.area>1: P.append(dict(ref=e['referans'],id=e['id'],g=g,ring=[p[:2] for p in e['noktalar']]))
tree=STRtree([p['g'] for p in P]); drop=set()
for i,p in enumerate(P):
  if i in drop: continue
  for j in tree.query(p['g']):
    if j>i and j not in drop:
      q=P[j]['g']
      if abs(q.area-p['g'].area)<0.01*p['g'].area and p['g'].intersection(q).area>0.98*p['g'].area: drop.add(j)
P=[p for i,p in enumerate(P) if i not in drop]
sel=[]
for p in P:
  if not p['g'].intersects(pg): continue
  r=p['g'].intersection(pg).area/p['g'].area
  if r>=0.5: p['oran']=r; sel.append(p)
print('toplam parsel',len(P),'seçilen',len(sel),round(sum(p['g'].area for p in sel)/1e4,1),'ha; poligon',round(pg.area/1e4,1))
tree=STRtree([p['g'] for p in sel])
for p in sel: p['lab']=''
for ref,t,c in TX:
  pt=Point(c)
  for j in tree.query(pt):
    if sel[j]['g'].contains(pt) and not sel[j]['lab']: sel[j]['lab']=t
# mahalle
ms=json.load(open('/mnt/user-data/uploads/ma/_izgaz_metraj/mahsinir.json',encoding='utf-8-sig'))['elemanlar']
mp=[Polygon([q[:2] for q in e['noktalar']]).buffer(0) for e in ms if e['level'] in('BEL_MAH_SıNıRı','KÖY_SıNıRı') and e['tip'] in('Shape','ComplexShape') and len(e.get('noktalar',[]))>=4]
mn=json.load(open('/mnt/user-data/uploads/ma/_izgaz_metraj/mahadi.json',encoding='utf-8-sig'))['elemanlar']
mt=STRtree(mp); name={}
LBL=[(e['metin'].strip().strip('()'),Point(e['konum'][:2])) for e in mn]
for t,pt in LBL:
  for j in mt.query(pt):
    if mp[j].contains(pt): name.setdefault(j,t)
for j,g in enumerate(mp):
  if j not in name: name[j]=min(LBL,key=lambda x:g.distance(x[1]))[0]+' *'
def mah(pt):
  for j in mt.query(pt):
    if mp[j].contains(pt): return name[j]
  return min(LBL,key=lambda x:pt.distance(x[1]))[0]+' *'
agg=collections.defaultdict(lambda:[0,0.0])
for p in sel:
  p['mah']=mah(p['g'].representative_point()); p['ilce']='KANDIRA' if p['ref']=='KANDIRA.DGN' else 'İZMİT'
  a=agg[(p['ilce'],p['mah'])]; a[0]+=1; a[1]+=p['g'].area
for k,v in sorted(agg.items()): print(k,v[0],round(v[1]/1e4,2))
for p in sel: p['g']=p['g'].wkb
pickle.dump((sel,{k:list(v) for k,v in agg.items()}),open('sel3.pkl','wb'))
