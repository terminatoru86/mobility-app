import json,re,subprocess,time,urllib.parse,collections,concurrent.futures as cf,hashlib,os
def get(u,d=None,t=60):
    a=['curl','-s','-m',str(t)]+(['-d',urllib.parse.urlencode(d)] if d else [])+[u]
    try: return json.loads(subprocess.run(a,capture_output=True,text=True).stdout)
    except Exception: return {}
T=['park amenities','park amenity','site amenities','site amenity','park assets','park asset','street furniture','site furnishings','site furniture','park furniture','park furnishings','park features','park facilities points','park equipment','recreation amenities','trail amenities','trail amenity','trailhead amenities','campus amenities','downtown amenities','streetscape','streetscape assets','public amenities','city amenities','outdoor amenities','park inventory','parks inventory','park points','park infrastructure','amenity points','amenities','benches','bench trash','bike rack bench','parks and recreation assets','playground amenities','furnishings','greenway amenities','greenway assets','bikeway amenities','station amenities','bus stop amenities','bus stops','transit stops amenities','school facilities points','library amenities','beach amenities','marina amenities','parking facilities','parking lots motorcycle','parks points of interest','trail points of interest','points of interest parks','wayfinding','rest area amenities','water fountain','air pump','bicycle pump','bike pump','bike station','bike share','bicycle facilities points','cyclist services','bike map points','active transportation points','bike hub','secure bike parking','bike cage','bikestation','bike shelter','bicycle shelter','bicycle hub','commuter bike','university map points','campus map']
S={}
def srch(t):
    o=[]
    for st in range(1,400,100):
        q=urllib.parse.urlencode({'q':f'title:({t}) OR tags:("{t}") AND type:"Feature Service"' if 0 else f'"{t}" AND (type:"Feature Service" OR type:"Map Service")','num':100,'start':st,'bbox':'-125,24,-66,49.5','f':'json','sortField':'modified','sortOrder':'desc'})
        j=get('https://www.arcgis.com/sharing/rest/search?'+q); R=j.get('results',[]); o+=[(r.get('url','') or '',r.get('title'),r.get('owner'),r.get('modified'),r.get('extent')) for r in R]
        if len(R)<100: break
    return o
with cf.ThreadPoolExecutor(6) as p:
    for o in p.map(srch,T):
        for u,t,w,m,e in o:
            if u and m and m>1420070400000: S.setdefault(u.rstrip('/'),(t,w,m,e))
print('services',len(S),flush=True); json.dump(S,open('/tmp/po/serv.json','w'))
P=re.compile(r'propos|request|survey|counts?\b|counter|planned|candidate|suitab|crash|collision|study|draft|\btest|sample|training|demo|template|exercise|homework|tutorial|copy',re.I)
def lay(k):
    u,(t,w,m,e)=k
    if P.search(t or ''): return []
    j=get(u+'?f=json',t=25); L=[]
    if re.search(r'/\d+$',u): L=[(u,j)] if j.get('geometryType')=='esriGeometryPoint' else []
    else:
        for l in (j.get('layers') or [])[:40]:
            if l.get('geometryType') in(None,'esriGeometryPoint') and not l.get('subLayerIds') and not P.search(l.get('name') or ''): L.append((f"{u}/{l['id']}",None))
    o=[]
    for lu,lj in L:
        lj=lj or get(lu+'?f=json',t=25)
        if lj.get('geometryType')!='esriGeometryPoint': continue
        F=lj.get('fields') or []; tx=[f['name'] for f in F if f['type']=='esriFieldTypeString' and (f.get('length') or 0)<2000 and not re.search('globalid|user|creator|editor|url|email|photo|image',f['name'],re.I)][:25]; nm=(lj.get('name') or '')
        dom=[(f['name'],c['code']) for f in F if f.get('domain') and f['domain'].get('codedValues') for c in f['domain']['codedValues'] if re.search(r'(bike|bicycle|cycle).{0,14}(rack|park|lock|storage|repair|station|pump|corral|room|shelter|stand)|fix-?it|motorcycle.{0,9}park|tire pump|air pump',str(c['name']),re.I) and not re.search('propos|future',str(c['name']),re.I)]
        st=[]; 
        for f in ([f for f in F if f['type']!='esriFieldTypeString' and re.search(r'bi(ke|cycle)_?.{0,3}(rack|park)|rack',f['name'],re.I)]): st.append(f"{f['name']} > 0" if re.search('Integer|Double|Single',f['type']) else None)
        st+= [f"{f['name']} IN ('Yes','Y','YES','yes','1','True')" for f in F if f['type']=='esriFieldTypeString' and re.search(r'bi(ke|cycle)_?.{0,3}(rack|park|repair|pump)',f['name'],re.I)]
        W=[f"UPPER({f}) LIKE '%BIKE%RACK%' OR UPPER({f}) LIKE '%BICYCLE%RACK%' OR UPPER({f}) LIKE '%BIKE%PARKING%' OR UPPER({f}) LIKE '%BICYCLE PARKING%' OR UPPER({f}) LIKE '%BIKE%REPAIR%' OR UPPER({f}) LIKE '%BICYCLE%REPAIR%' OR UPPER({f}) LIKE '%BIKE LOCKER%' OR UPPER({f}) LIKE '%BIKE%PUMP%' OR UPPER({f}) LIKE '%FIX-IT%' OR UPPER({f}) LIKE '%FIXIT%' OR UPPER({f}) LIKE '%MOTORCYCLE PARK%'" for f in tx]
        W+= [f"{a} = {json.dumps(b) if not isinstance(b,str) else chr(39)+b.replace(chr(39),chr(39)*2)+chr(39)}" for a,b in dom]+[x for x in st if x]
        if re.search(r'(bike|bicycle).{0,14}(rack|park|lock|storage|repair|station|pump|corral|shelter|hub)|fix-?it',nm,re.I): W=['1=1']
        if not W: continue
        c=get(lu+'/query',{'where':' OR '.join(f'({x})' for x in W),'returnCountOnly':'true','f':'json'},45).get('count')
        if c is None and len(W)>1:
            G=[x for x in W if get(lu+'/query',{'where':x,'returnCountOnly':'true','f':'json'},30).get('count')]; W=G; c=sum(1 for _ in G) and get(lu+'/query',{'where':' OR '.join(f'({x})' for x in G),'returnCountOnly':'true','f':'json'},45).get('count')
        if c: o.append({'url':lu,'title':t,'owner':w,'mod':m,'layer':nm,'n':c,'where':' OR '.join(f'({x})' for x in W),'edit':(lj.get('editingInfo') or {}).get('dataLastEditDate') or (lj.get('editingInfo') or {}).get('lastEditDate')})
    return o
O=[]; n=0
with cf.ThreadPoolExecutor(14) as p:
    for o in p.map(lay,list(S.items())):
        n+=1; O+=o
        if n%250==0: print(n,len(S),len(O),flush=True); json.dump(O,open('/tmp/po/lay.json','w'))
json.dump(O,open('/tmp/po/lay.json','w')); print('DONE',len(O),sum(x['n'] for x in O),flush=True)
