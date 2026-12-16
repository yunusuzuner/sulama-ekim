import json,glob,pickle,collections
from shapely.geometry import Polygon,Point,LineString
from shapely.strtree import STRtree
from shapely import wkb
from pyproj import Transformer
T=Transformer.from_crs(5254,4326,always_xy=True)
S='/home/claude/sul/'
E={}
for f in glob.glob(S+'pt3/*.json')+glob.glob(S+'pt4/*.json')+glob.glob(S+'pt6/*.json')+glob.glob(S+'pt8/*.json')+glob.glob(S+'pt10/*.json'):
  for e in json.load(open(f,encoding='utf-8-sig'))['elemanlar']: E[(e['referans'],e['id'])]=e
TX=[]
for f in glob.glob(S+'pt/*.json')+glob.glob(S+'pt2/*.json')+glob.glob(S+'pt5/*.json')+glob.glob(S+'pt7/*.json')+glob.glob(S+'pt9/*.json')+glob.glob(S+'pt11/*.json'):
  for e in json.load(open(f,encoding='utf-8-sig'))['elemanlar']:
    if e['tip']=='Text': TX.append((e['metin'],e['konum'][:2]))
P=[]
for (ref,i),e in E.items():
  g=Polygon([p[:2] for p in e['noktalar']])
  if g.area>1: P.append(dict(ref=ref,id=i,g=g))
tree=STRtree([p['g'] for p in P]); drop=set()
for i,p in enumerate(P):
  if i in drop: continue
  for j in tree.query(p['g']):
    if j>i and j not in drop:
      q=P[j]['g']
      if abs(q.area-p['g'].area)<0.01*p['g'].area and p['g'].intersection(q).area>0.98*p['g'].area: drop.add(j)
P=[p for i,p in enumerate(P) if i not in drop]
pg0=pickle.load(open(S+'sa_poly.pkl','rb'))
n0=len(P)
def keep_(g):
  c=g.centroid;d=c.distance(pg0)
  if c.x<518500 and c.y>4534600: return False
  return d<=5000
P=[p for p in P if keep_(p['g'])]
print('uzak elenen',n0-len(P))
tree=STRtree([p['g'] for p in P])
for p in P: p['lab']=''
for t,c in TX:
  pt=Point(c)
  for j in tree.query(pt):
    if not P[j]['lab'] and P[j]['g'].contains(pt): P[j]['lab']=t
keep,dropk,agg,aggd=pickle.load(open(S+'sel4.pkl','rb'))
K={(p['ref'],p['id']):p for p in keep}; D={(p['ref'],p['id']):p for p in dropk}
# mahalle for all
ms=json.load(open('/mnt/user-data/uploads/ma/_izgaz_metraj/mahsinir.json',encoding='utf-8-sig'))['elemanlar']
mp=[Polygon([q[:2] for q in e['noktalar']]).buffer(0) for e in ms if e['level'] in('BEL_MAH_SıNıRı','KÖY_SıNıRı') and e['tip'] in('Shape','ComplexShape') and len(e.get('noktalar',[]))>=4]
mn=json.load(open('/mnt/user-data/uploads/ma/_izgaz_metraj/mahadi.json',encoding='utf-8-sig'))['elemanlar']
mt=STRtree(mp); name={}
LBL=[(e['metin'].strip().strip('()'),Point(e['konum'][:2])) for e in mn]
for t,pt in LBL:
  for j in mt.query(pt):
    if mp[j].contains(pt): name.setdefault(j,t)
for j,g in enumerate(mp):
  if j not in name: name[j]=min(LBL,key=lambda x:g.distance(x[1]))[0]
def mah(pt):
  for j in mt.query(pt):
    if mp[j].contains(pt): return name[j]
  return min(LBL,key=lambda x:pt.distance(x[1]))[0]
MAH=[];mi={}
def enc(coords):
  out=[];px=py=0
  for x,y in coords:
    lo,la=T.transform(x,y); X=round(lo*1e7);Y=round(la*1e7); out+= [X-px,Y-py]; px,py=X,Y
  return out
feats=[]
for p in P:
  k=(p['ref'],p['id'])
  st=1 if k in K else (2 if k in D else 0)
  m=(K.get(k) or D.get(k) or {}).get('mah') or mah(p['g'].representative_point())
  m=m.replace(' *','')
  if m not in mi: mi[m]=len(MAH); MAH.append(m)
  g=p['g'].simplify(0.4,preserve_topology=True)
  feats.append([st,0 if p['ref']=='KANDIRA.DGN' else 1,mi[m],p['lab'],round(p['g'].area),enc(list(g.exterior.coords)[:-1]),('K' if p['ref']=='KANDIRA.DGN' else 'I')+str(p['id'])])
# lines
ml=json.load(open('/mnt/user-data/uploads/ma/_izgaz_metraj/msuyu.json',encoding='utf-8-sig'))['elemanlar']
LV=[];li={};lines=[]
for e in ml:
  lv=e['level'].replace('MSUYU_','')
  if lv not in li: li[lv]=len(LV); LV.append(lv)
  g=LineString([q[:2] for q in e['noktalar']]).simplify(0.3)
  lines.append([li[lv],round(LineString([q[:2] for q in e['noktalar']]).length,1),enc(list(g.coords))])
# sulama alanı & kırsal
pg=pickle.load(open(S+'sa_poly.pkl','rb'))
sa=[enc(list(pg.exterior.coords)[:-1])]
kr=[enc(list(wkb.loads(g).simplify(0.5).exterior.coords)[:-1]) for l,g,i in pickle.load(open(S+'kirsal.pkl','rb'))]
out=dict(mah=MAH,lv=LV,p=feats,l=lines,sa=sa,kr=kr)
s=json.dumps(out,ensure_ascii=False,separators=(',',':'))
open('/home/claude/harita/data.json','w').write(s)
print(len(feats),collections.Counter(f[0] for f in feats),len(s)/1e6,'MB')
