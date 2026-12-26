import re
s=open('/tmp/po/sel.py').read()
s=s.replace("rack|park|lock|storage|corral","rack|parking|lock|storage|corral",1).replace(r"20(0\d|1[0-4])\b'",r"(?<!\d)20(0\d|1[0-4])(?!\d)'",1)
s=s[:s.index("json.dump({u:v")]
exec(s)
DROP=re.compile(r'Citi Bike|SRTP|output \(2\)|Bikes? ?_?parked|Mobiltel|JOASURVEYS|NWLON|Lexington_|Downtown Parking Space|Rio_Reimagined|Third Spaces|Sidewalk Gap|Florida Parks and Outdoor|OPS Playground|COVID|Accident|Buffer|LP_KML|OpenGovHCP4|TTC_apr|Bus ?_?Stops AM|Affordable|Quick Capture|Training|Unfunded|Needed|Businesses|Best Location|Trash Can Inst|Bike Lane Map Fixes|Open Source Places|OpenSourcePlaces|Address ?Points|Editing Map|Park Finde|Story Map Data|Nearest|Assessment|3D Site|Archive|Site_Furnishings$',re.I)
OWN=re.compile(r'Joe.Shoffner|cmpiel_flc|dmitsova|ndejonge|amarasco1|KTustin|nchinwalla|vwolfley|Suzi_Aerial|jhawkins_gda|d_ceballos|ameezan|ludwigt6',re.I)
CEN=re.compile(r'\bparks?\b(?! ?(asset|amenit|feature|furn|equip|invent|infra|ped))|open space|recreation ?sites|playground|destinations|public access point|parks ?point',re.I)
new=[];seen={c:[] for c in cat}; rep=[]; import datetime
PK=re.compile(r'^(park_?name|parkname|park|site_?name|sitename|facility_?name|location_?name|property|parkunit|trail_?name|trail|building|bldg.*name|stop_?name|on_street|address|nearest.*)$',re.I)
G={c:collections.defaultdict(list) for c in cat}
def near(c,la,lo,r):
    i,j=int(la*2000),int(lo*2000); return any(math.hypot((la-a)*111320,(lo-b)*111320*math.cos(math.radians(la)))<r for x in(-1,0,1) for y in(-1,0,1) for a,b,_ in G[c].get((i+x,j+y),()))
for n,t,s_,e,cc in sorted(out,key=lambda x:-(x[2]['edit'] or x[2]['mod'])):
    ti=(s_['title'] or '').replace('_',' '); tl=ti+' | '+s_['layer'].replace('_',' ')
    if DROP.search((s_['title'] or '')+' '+s_['layer']) or OWN.search(s_['owner'] or '') or DROP.search(ti): continue
    k0=0; cent=CEN.search(s_['layer'].replace('_',' ')) 
    for u,la,lo,a,h in B[s_['url']]: pass
    for c,la,lo,a,ev in [r for r in ALL[s_['url']]] if 0 else []: pass
    for c,la,lo,a,ev in KEEP[s_['url']]:
        if cent and (ev=='text' or ev.startswith('field')) : continue
        R=13 if c=='rack' else 30
        if TR[c].query(k(np.array([[la,lo]])))[0][0]<=R or near(c,la,lo,R): 
            continue
        yr=[int(m) for q,v in a.items() if re.search('install|year|built',q,re.I) for m in re.findall(r'(?<!\d)(19\d\d|20[0-2]\d)(?!\d)',str(v))]
        yr+=[time.gmtime(v/1000).tm_year for q,v in a.items() if re.search('install|verif|built|collect|survey',q,re.I) and isinstance(v,(int,float)) and 6e11<v<2e12]
        if yr and max(yr)<=2014: continue
        pn=next((re.sub(r'\s+',' ',str(v)).strip() for q,v in a.items() if PK.match(q) and isinstance(v,str) and 3<len(v)<60 and not re.search(r'@|http|\d{5,}|^\W',v)),'')
        pn=re.sub(r'(?i)[ -]*(bike|bicycle) ?racks?$','',pn).replace('_',' ').strip()
        if re.fullmatch(r'(?i)land|downtown|both|water|pdtext|park-?\d+|neighborhood park|bicycle parking|n/?a|none|other|yes|city|parks?|trail|open|[A-Z]{1,5}\d*|.{0,3}',pn): pn=''
        if pn.isupper(): pn=re.sub(r"(?<=')S\b",'s',pn.title())
        G[c][int(la*2000),int(lo*2000)].append((la,lo,1)); k0+=1
        nm={'rack':'Bike rack','repair':'Bike repair station','pump':'Air pump for bikes','moto':'Motorcycle parking'}[c]+(', '+pn if pn else '')
        i='usr/y'+hashlib.md5(f'portal|{c}|{la}|{lo}'.encode()).hexdigest()[:10]
        co=s_['county']; T_={'amenity':cat[c],'name':nm,'access':'yes','source':f"{ti[:60].strip()} (public map{', '+co[0]+' '+co[1] if co else ''}, {time.strftime('%Y',time.gmtime((s_['edit'] or s_['mod'])/1000))})"}
        cap=next((int(v) for q,v in a.items() if re.search(r'^(capacity|num_?bikes|bike_?capacity|spaces|bike_?spaces)$',q,re.I) and str(v).isdigit() and 0<int(v)<200),0)
        if c=='rack':
            T_['bicycle_parking']='stands'
            if cap: T_['capacity']=str(cap)
        new.append([i,la,lo,T_,s_['url']])
    if k0: rep.append([k0,t,ti,s_['layer'],s_['county'],s_['url'],time.strftime('%Y-%m',time.gmtime((s_['edit'] or s_['mod'])/1000))])
rep.sort(key=lambda r:-r[0]); json.dump([new,rep],open('/tmp/po/new.json','w'),ensure_ascii=False); print(len(new),len({x[0] for x in new}),collections.Counter(x[3]['amenity'] for x in new),len(rep)); [print(r[0],r[1],r[2][:40],'|',r[3][:26],'|',r[4],r[6]) for r in rep[:60]]; print([x[3]['name'] for x in new[::190]])
