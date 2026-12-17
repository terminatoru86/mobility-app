"""Find public-records contact emails on municipal / county websites.
For each site in tool/crawl/sites.json (shard i of n): fetch the home page, then up to 10 same-site pages whose link text or
URL mentions clerk / records / FOIA / contact / recorder / auditor / administration; collect mailto: and plain-text emails
of the same domain family and links to records-request portals (NextRequest, GovQA, JustFOIA, ...).
Output: out/emails_<shard>.json  [{site, emails:[...ranked], portals:[...], final_url, err}]
    python3 tool/crawl/crawl_emails.py <shard> <nshards>
"""
import sys, json, re, asyncio, urllib.parse, aiohttp, html as H, urllib.robotparser
SH, N = int(sys.argv[1]), int(sys.argv[2])
sites = json.load(open('tool/crawl/sites.json'))[SH::N]
UA = 'Mozilla/5.0 (compatible; MOBIlityContactFinder/1.0; public records contact lookup)'
ER = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}')
LINK = re.compile(r'<a\s[^>]*href\s*=\s*["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)
WANT = re.compile(r'clerk|record|foia|foil|opra|right.to.know|open.records|public.info|contact|recorder|auditor|administrat|staff|directory|secretary|manager', re.I)
PORT = re.compile(r'nextrequest|govqa|mycusthelp|justfoia|accessgov|seamlessdocs|civicplus\.com/.*form|records?[-_ ]?request|public[-_ ]?records|foia', re.I)
BADE = re.compile(r'\.(png|jpe?g|gif|svg|webp|css|js)$|example\.|sentry|wixpress|godaddy|domain|webmaster@|noreply|no-reply|donotreply|police|sheriff|pd@|fire@|court|jail|911|@(civicplus|revize|granicus|municode)', re.I)
def rank(e):
    l = e.split('@')[0]
    if re.search(r'record|foia|foil|opra|rtk|prr|publicinfo|openrec', l): return 0
    if re.search(r'clerk|recorder|secretary', l): return 1
    if re.search(r'auditor|admin|manager|mayor|info|city|town|village|county|office|hall|contact|general', l): return 2
    return 3
def fam(host): 
    p = host.lower().split('.'); return '.'.join(p[-2:]) if len(p) >= 2 else host
async def get(s, url, raw=False):
    try:
        async with s.get(url, timeout=aiohttp.ClientTimeout(total=20), allow_redirects=True, ssl=False) as r:
            if r.status >= 400 or (not raw and 'html' not in r.headers.get('content-type', 'text/html')): return None, str(r.url)
            return (await r.text(errors='ignore'))[:800000], str(r.url)
    except Exception as e: return None, url
def scan(html, base, E, P, host):
    for m in LINK.finditer(html):
        h = m.group(1).strip(); t = re.sub('<[^>]+>', ' ', m.group(2))
        if h.lower().startswith('mailto:'):
            E.add(urllib.parse.unquote(h[7:].split('?')[0]).strip().lower()); continue
        try: u = urllib.parse.urljoin(base, h)
        except Exception: continue
        if PORT.search(u) and re.search(r'request|portal|form|nextrequest|govqa|justfoia|mycusthelp', u + t, re.I): P.add(u[:200])
    for m in re.finditer(r'data-cfemail="([0-9a-fA-F]+)"|email-protection#([0-9a-fA-F]+)', html):
        x = m.group(1) or m.group(2)
        try:
            k = int(x[:2], 16); E.add(''.join(chr(int(x[i:i + 2], 16) ^ k) for i in range(2, len(x), 2)).lower())
        except Exception: pass
    t = H.unescape(re.sub(r'<[^>]+>', ' ', html))
    t = re.sub(r'\s*[\[\(\{]\s*at\s*[\]\)\}]\s*', '@', t, flags=re.I); t = re.sub(r'\s*[\[\(\{]\s*dot\s*[\]\)\}]\s*', '.', t, flags=re.I)
    for e in ER.findall(t): E.add(e.lower())
    for e in ER.findall(H.unescape(html)): E.add(e.lower())
def cand(html, base, host):
    out = []
    for m in LINK.finditer(html):
        h = m.group(1); t = re.sub('<[^>]+>', ' ', m.group(2))
        if not WANT.search(h + ' ' + t): continue
        try: u = urllib.parse.urljoin(base, h).split('#')[0]
        except Exception: continue
        if urllib.parse.urlparse(u).hostname and fam(urllib.parse.urlparse(u).hostname) == fam(host) and not re.search(r'\.(pdf|docx?|xlsx?|jpg|png|zip)$', u, re.I):
            out.append((0 if re.search(r'clerk|record|foia|opra|open.records|right.to.know', h + t, re.I) else 1, u))
    seen, res = set(), []
    for _, u in sorted(out):
        if u not in seen: seen.add(u); res.append(u)
    return res[:10]
async def one(s, site, sem):
    try:
        return await one_(s, site, sem)
    except Exception as e:
        return {'site': site, 'err': str(e)[:100]}
async def one_(s, site, sem):
    async with sem:
        E, P = set(), set(); final = None
        for pre in ('https://', 'https://www.', 'http://'):
            html, final = await get(s, pre + site)
            if html: break
        if not html: return {'site': site, 'err': 'unreachable'}
        host = urllib.parse.urlparse(final).hostname or site
        scan(html, final, E, P, host)
        rp = urllib.robotparser.RobotFileParser()
        try:
            rt, _ = await get(s, f'{urllib.parse.urlparse(final).scheme}://{host}/robots.txt', raw=True)
            rp.parse((rt or '').splitlines())
        except Exception: rp.parse([])
        if not rp.can_fetch(UA, final): return {'site': site, 'err': 'robots'}
        base = f'{urllib.parse.urlparse(final).scheme}://{host}'
        extra = [base + p for p in ('/directory.aspx', '/Directory.aspx', '/staff-directory', '/contact-us', '/contact')]
        for u in [u for u in cand(html, final, host) + extra if rp.can_fetch(UA, u)][:14]:
            h2, f2 = await get(s, u)
            if h2: scan(h2, f2, E, P, host)
        fams = {fam(site), fam(host)}
        good = [e for e in E if e.count('@') == 1 and '.' in e.split('@')[1] and not BADE.search(e) and len(e) < 80]
        same = [e for e in good if fam(e.split('@')[1]) in fams]
        other_gov = [e for e in good if e not in same and re.search(r'\.(gov|us)$', e)]
        em = sorted(set(same), key=lambda e: (rank(e), len(e))) + sorted(set(other_gov), key=rank)
        return {'site': site, 'final_url': final, 'emails': em[:6], 'portals': sorted(P)[:4]}
async def main():
    sem = asyncio.Semaphore(30); out = []
    async with aiohttp.ClientSession(headers={'User-Agent': UA}, connector=aiohttp.TCPConnector(limit=60, limit_per_host=2)) as s:
        for i in range(0, len(sites), 300):
            out += await asyncio.gather(*[one(s, x, sem) for x in sites[i:i + 300]])
            print(SH, i + 300, sum(1 for r in out if r.get('emails')), flush=True)
    import os; os.makedirs('out', exist_ok=True)
    json.dump(out, open(f'out/emails_{SH}.json', 'w'))
asyncio.run(main())
