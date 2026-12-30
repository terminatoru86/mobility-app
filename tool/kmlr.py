import re,html,glob
def pm(path):
    t=open(path).read();c=lambda s:html.unescape(re.sub(r'<!\[CDATA\[(.*?)\]\]>',r'\1',s,flags=re.S)).strip()
    for f in re.findall(r'<Folder>(.*?)</Folder>',t,re.S):
        fn=c(re.search(r'<name>(.*?)</name>',f,re.S)[1])
        for p in re.findall(r'<Placemark>(.*?)</Placemark>',f,re.S):
            n=re.search(r'<name>(.*?)</name>',p,re.S);d=re.search(r'<description>(.*?)</description>',p,re.S);st=re.search(r'<styleUrl>(.*?)<',p)
            g=[[tuple(map(float,x.split(',')[:2])) for x in q.split()] for q in re.findall(r'<coordinates>(.*?)</coordinates>',p,re.S)]
            yield fn,c(n[1]) if n else '',re.sub(r'<[^>]+>',' ',c(d[1])) if d else '',st and st[1],'L' if '<LineString>' in p else 'G' if '<Polygon>' in p else 'P',g
