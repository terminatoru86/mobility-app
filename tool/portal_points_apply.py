import json,csv,gzip,re,glob,collections,numpy as np
from scipy.spatial import cKDTree
V='/tmp/verif26/'
def k(a):
    a=np.radians(np.asarray(a,float)); return np.c_[np.cos(a[:,0])*np.cos(a[:,1]),np.cos(a[:,0])*np.sin(a[:,1]),np.sin(a[:,0])]*6371000
P=list(csv.DictReader(open(V+'points_to_fix.csv'))); lev=collections.defaultdict(set); [lev[r['id']].add(r['level']+'|'+r['why']) for r in P]
print(collections.Counter(r['level'] for r in P))
N=json.load(open('/tmp/po/add.json')); f='data/city_bike_layers.json'; mine={x[0] for x in N}; d=[x for x in json.load(open(f)) if x[0] not in mine]
H=json.load(open('/tmp/po/have.json')); T={c:cKDTree(k([p[:2] for p in v])) for c,v in H.items()}
G=collections.defaultdict(list); out=[]; c=collections.Counter()
for i,la,lo,t in N:
    L=lev.get(i,()); 
    if any(x.startswith('remove') for x in L) or i=='usr/yd0e1633203': c['removed']+=1; continue
    a=t['amenity']; R=13 if a=='bicycle_parking' else 30; q=k([[la,lo]])
    if T[a].query(q)[0][0]<=R: c['dup app']+=1; continue
    if G[a] and np.sqrt(((np.array(G[a])-q)**2).sum(1)).min()<=R: c['dup self']+=1; continue
    G[a].append(q[0])
    if any('code in name' in x for x in L): t['name']=t['name'].split(',')[0]
    if any('point is the' in x for x in L): t['description']='Marked at the stop, park or beach access; the rack is close by.'; c['approx']+=1
    out.append([i,la,lo,t])
json.dump(d+out,open(f,'w'),ensure_ascii=False,separators=(',',':')); print(c,len(out),collections.Counter(x[3]['amenity'] for x in out),len(d))
R=collections.defaultdict(list); [R[r['id']].append(r) for r in csv.DictReader(open(V+'routes_to_fix.csv'))]
seen=set(); c=collections.Counter(); gone=set()
for g in sorted(glob.glob('data/trails_osm/*.json.gz')):
    z=[]
    for x in json.load(gzip.open(g)):
        w=R.get(x['id'],[])
        if x['id'] in seen: c['same id']+=1; continue
        if any(r['why']=='duplicate of app route' or r['why'].startswith('duplicate in the set') and r['other'] not in gone and r['other']!=x['id'] for r in w): gone.add(x['id']); c['dup']+=1; continue
        n=re.sub(r'(?i)\b(trail|greenway|path|bikeway) (path|trail)$',r'\1',x['name'])
        for r in w:
            if r['why'].startswith('name') and 'Trail path' not in r['why']: print(r['why'],'|',x['name'],x['id'])
        n=re.sub(r' \((former|closed)\)','',re.sub(r';[^;]*?(?=( path| trail|$))','',n)); n=n[0].upper()+n[1:]
        c['renamed']+=n!=x['name']; x['name']=n; seen.add(x['id']); z.append(x)
    open(g,'wb').write(gzip.compress(json.dumps(z,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)); print(g,len(z),round(sum(x['km'] for x in z)))
print(c)
