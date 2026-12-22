import sys,json,pymupdf,re
sys.path[:0]=['/home/claude/geomap/tool','/home/claude/mob2/tool','/home/claude']
import gref,numpy as np
from shapely.geometry import LineString
from shapely.ops import linemerge
U='/mnt/user-data/uploads/Downloads/'
def G(q):
    g=gref.geocode(q); assert g and g[2]>95,q; return g[0],g[1]
CFG={
 'forsyth':(U+'Forsyth_Bikeways_Map.pdf',72/100,[((482,634),'W Weaver Rd & Oakland Ave, Forsyth, IL'),((711,632),'W Weaver Rd & Forsyth Pkwy, Forsyth, IL'),((482,898),'Hickory Point Rd & Oakland Ave, Forsyth, IL'),((655,894),'W Hickory Point Rd & S MacArthur Rd, Forsyth, IL'),((916,492),'Cox St & Elwood St, Forsyth, IL'),((486,372),'E Forsyth Rd & Oakland Ave, Forsyth, IL'),((396,634),'W Weaver Rd & Hundley Rd, Forsyth, IL'),((829,690),'Marion Ave & US Highway 51, Forsyth, IL'),((830,493),'Cox St & US Highway 51, Forsyth, IL'),((917,430),'Ruehl St & Elwood St, Forsyth, IL')],
   lambda z:(tuple(round(x,2) for x in z.get('color') or ()) in {(0.94,0.63,0.18),(0.12,0.83,0.31),(0.0,0.0,0.0)}) and round(z.get('width') or 0,1)==1.2 and not (z.get('dashes') or '').strip('[] 0'),(150,195,1015,1030)),
 'newprague':(U+'Sidewalks and trails aug 2025.pdf',72/45,[((668,632),'Main St & Columbus Ave N, New Prague, MN'),((663,253),'12th St NE & Columbus Ave N, New Prague, MN'),((666,440),'7th St NE & Columbus Ave N, New Prague, MN'),((897,632),'Main St E & 10th Ave SE, New Prague, MN'),((229,628),'Main St W & 11th Ave NW, New Prague, MN'),((471,767),'5th St SW & 4th Ave SW, New Prague, MN'),((893,715),'3rd St SE & 10th Ave SE, New Prague, MN')],
   lambda z:tuple(round(x,2) for x in z.get('color') or ())==(0.3,0.45,0.0) and round(z.get('width') or 0)==4,(55,55,1292,1025))}
out={}
for k,(f,s,gc,flt,box) in CFG.items():
    pts=[];
    for p,q in gc:
        try: pts.append((p,G(q),q))
        except AssertionError as e: print('no',e)
    while True:
        A,r=gref.fit([p for p,_,_ in pts],[l for _,l,_ in pts])
        i=int(np.argmax(r))
        if r[i]>25 and len(pts)>4: print('drop',pts[i][2],round(r[i]));pts.pop(i)
        else: break
    print(k,len(pts),'max err m',round(max(r),1))
    ls=[]
    for z in pymupdf.open(f)[0].get_drawings():
        if not flt(z): continue
        c=[]
        for it in z['items']:
            P=[it[1],it[2]] if it[0]=='l' else [it[1]]+[pymupdf.Point(*( (1-t)**3*np.array(it[1])+3*(1-t)**2*t*np.array(it[2])+3*(1-t)*t*t*np.array(it[3])+t**3*np.array(it[4]))) for t in (.25,.5,.75,1)] if it[0]=='c' else []
            if not P: continue
            P=[(p.x/s,p.y/s) for p in P]
            if c and abs(c[-1][0]-P[0][0])+abs(c[-1][1]-P[0][1])<.3: c+=P[1:]
            else:
                if len(c)>1: ls.append(c)
                c=P
        if len(c)>1: ls.append(c)
    ls=[c for c in ls if all(box[0]<=x<=box[2] and box[1]<=y<=box[3] for x,y in c)]
    out[k]=[[gref.apply(A,x,y) for x,y in c] for c in ls]
    from math import cos,radians,hypot
    print('  linii',len(ls),'km',round(sum(hypot((b[0]-a[0])*111.32*cos(radians(a[1])),(b[1]-a[1])*110.54) for c in out[k] for a,b in zip(c,c[1:])),1))
json.dump(out,open('/tmp/n21/pdf_lines.json','w'))
