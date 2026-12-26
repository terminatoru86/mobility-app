import hashlib,json,re,collections,math,time,numpy as np
from scipy.spatial import cKDTree
S,O=json.load(open('/tmp/po/raw.json')); H=json.load(open('/tmp/po/have.json')); k=lambda a:(lambda r:np.c_[np.cos(r[:,0])*np.cos(r[:,1]),np.cos(r[:,0])*np.sin(r[:,1]),np.sin(r[:,0])]*6371000)(np.radians(a))
cat={'rack':'bicycle_parking','repair':'bicycle_repair_station','pump':'compressed_air','moto':'motorcycle_parking'}
TR={c:cKDTree(k(np.array([p[:2] for p in H[a]]))) for c,a in cat.items()}
SHARE=re.compile(r'share|citi.?bike|blue.?bike|divvy|indego|bublr|healthy ?ride|pogoh|bcycle|b-cycle|lyft|\blime\b|cogo|relay|docking|gbfs|metro_?bike|bay ?wheels|biketown|bike ?hub|ridership|redwood|reddy|bike_?stations?\b|capital.?bike',re.I)
OSMC=re.compile(r'\bosm\b|openstreetmap|osm_',re.I); STU=re.compile(r'upenn|columbia|_mit|umass|harvard|tufts|northea|gmu|ucla|usc_|calpoly|berkeley|_HC$|hunter|toronto|fanshawe|_ocad|gatech|gtmaps|ufl\b|_ufl|uofmd|uofmaryl|wisc\b.*|wisc\.edu|utexas|_edu\b|\.edu|clemson|student|umich|asu_|_uw$|_uo_|UO_online|pomona|hunter|hamilto|smumn|tamu|okstate|slu|lsu|unc_|ncsu|vt_|umn',re.I)
T1=re.compile(r'(bike|bicycle|cycle)s?[ _-]{0,3}(rack|park|lock|storage|corral|shelter|cage|staple|loop|ring|stand|hoop)|\bBIKERACK',re.I); T2=re.compile(r'(bike|bicycle).{0,14}(repair|fix|maint|service|tool|work ?station)|fix-? ?it',re.I); T3=re.compile(r'(bike|bicycle|tire|air).{0,6}pump',re.I); T4=re.compile(r'motorcycle.{0,9}park',re.I)
NO=re.compile(r'\b(no|not|missing|without|needs?|propos\w*|future|planned|removed?|request\w*|recommend\w*|abandon\w*|demolish\w*|none|lacks?|inactive|retired|install|potential|add|to be|on bus|damaged beyond|shops?|store|selling|rentals?|lane|ln|unfunded|dismantled|broken)\b',re.I); ST=re.compile(r'status|phase|lifecycle|active|exist|condition',re.I); BADS=re.compile(r'propos|remov|future|plan|abandon|retire|inactive|demol|missing|not exist|^no$|decommission|request|conceptual',re.I)
def cls(v):
    v=re.sub(r'(bike|bicycle)?[ _-]*(pump|skills|bmx)[ _-]*(track|park|course)','',v,flags=re.I); return 'repair' if T2.search(v) else 'pump' if T3.search(v) else 'moto' if T4.search(v) and not T1.search(v) else 'rack' if T1.search(v) else None
B=collections.defaultdict(list); [B[r[0]].append(r) for r in O]; out=[]; P={}; KEEP={}
for s in S:
    tl=(s['title'] or '')+' '+s['layer']; W='1=1' in s['where']; ed=time.gmtime((s['edit'] or s['mod'])/1000).tm_year
    if OSMC.search(tl+s['url']) or ed<2015 or re.search(r'20(0\d|1[0-4])\b',tl) or STU.search(s['owner'] or ''): continue
    lk=cls(s['layer'].replace('_',' ')) or (cls((s['title'] or '').replace('_',' ')) if W else None)
    if SHARE.search(tl) and not cls(tl.replace('_',' ')): continue
    if W and not lk: continue
    R=[]
    for u,la,lo,a,h in B[s['url']]:
        if any(ST.search(q) and isinstance(v,str) and BADS.search(v) for q,v in a.items()): continue
        c=lk if W else None; ev=''
        if not W:
            hv=[(q,v) for q,v in h if len(v)<=60 and cls(v) and not NO.search(v) and not re.search('comment|note|descr|remark|http|name$|park$|location|street|addr|road|st_',q,re.I)]
            if not hv: hv=[(q,v) for q,v in h if re.search('comment|note|descr|amenit|feature|^name$|^label$',q,re.I) and cls(v) and not NO.search(v) and len(v)<160]; ev='text'
            if hv: c=cls(hv[0][1]); ev=ev or hv[0][0]+'='+hv[0][1]
            else:
                f=[(q,v) for q,v in a.items() if re.search(r'bi(ke|cycle)_?.{0,3}(rack|park)|^rack',q,re.I) and str(v).strip().lower() in('yes','y','true','1','2','3','4','5','6','7','8','9','10') ]
                if f: c='rack'; ev='field '+f[0][0]
        if c: R.append((c,la,lo,a,ev))
    if not R: continue
    n=collections.Counter(); 
    for c in set(r[0] for r in R):
        Q=[r for r in R if r[0]==c]; d=TR[c].query(k(np.array([[r[1],r[2]] for r in Q])))[0]; n[c]=int((d>(13 if c=='rack' else 30)).sum())
    P[s['url']]=[(c,la,lo) for c,la,lo,a,ev in R]; KEEP[s['url']]=R; out.append((sum(n.values()),len(R),s,collections.Counter(r[4] for r in R).most_common(2),dict(n)))
json.dump({u:v for u,v in P.items()},open('/tmp/po/pts.json','w')); out.sort(key=lambda x:-x[0]); json.dump(out,open('/tmp/po/sel.json','w'))
print(len(out),sum(o[0] for o in out)); 
for i,(n,t,s,e,c) in enumerate(out):
    if n>=8: print(i,n,'/',t,s['county'],s['owner'][:20],'|',(s['title'] or '')[:32],'|',s['layer'][:22],'|',time.strftime('%Y',time.gmtime((s['edit'] or s['mod'])/1000)),[(a[:36],b) for a,b in e][:1],c)
