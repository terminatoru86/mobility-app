import json,subprocess,re,sys
exec(open('tool/fix_dec31_check.py').read().split('import glob, subprocess')[0].replace("os.path.dirname(os.path.abspath(__file__))","'/home/claude/mobility-app/tool'"))
old=lambda f:json.loads(subprocess.check_output(['git','show','584cd162~1:data/trails_user/'+f]))
WALK=re.compile("Hepatica|Massasauga|Oakwoods|Black Cherry|Old Elm|Old Field|Old Mill|^Deer Trail|Glacier Ridge|Woodwhisper|Neighborway|Footpath|Cardinal Park Pathway|Ethel Springs|Wana B|Melcroft|Strabane|Rachel Carson|North Country|Sensory")
SF=' (bike access not confirmed)'
def nm(n):
    for a,b in FIX:n=n.replace(a,b)
    return n
T0=0
for f in('spc_pa_links.json','oakland_county_mi_trails_links.json','grays_harbor_wa_links.json','arcata_ca_links.json','dona_ana_nm_links.json','roseville_ca_links.json'):
    cur=load(f);ids={r['id'] for r in cur};add=[]
    for r in old(f):
        if r['id'] in ids or f.startswith('spc') and WALK.search(r['name']): continue
        n=nm(r['name'])
        if f.startswith('grays'): n=n.replace(' - use sidewalks',' (use the sidewalk)').replace('Pedstrian','Pedestrian')
        elif f.startswith('oakland'): n=n
        elif f.startswith('roseville'): n=re.sub('^Access ','Bike access, ',n)
        elif n in('Parking Lot','Lexington Lot','Red','Trail','Paved Multi-Use Trail'): n={'Red':'Red Trail, Hartwood Acres','Paved Multi-Use Trail':'Paved Multi-Use Trail, Moraine State Park'}.get(n,n)+SF
        else: n+=SF
        r['name']=n;G=split(r) if f.startswith(('spc','oak')) else [r['lines']]
        for i,ls in enumerate(G):
            q=dict(r,lines=ls,km=round(km(ls),2))
            if i:q['id']='a/'+hashlib.md5((r['id']+str(i)).encode()).hexdigest()[:12]
            add.append(q)
    cur+=add;save(f,cur);print(f,len(add),[a['name'] for a in add][:7]);T0+=len(add)
print(T0)
