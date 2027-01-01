"""Jan 2027: names and misfits in the lines imported from the links audit (run after the importers).   python3 tool/links_audit_clean.py"""
import json, re, subprocess, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
DROP = re.compile(r"snowmobile|\bprivate (rd|stock|open|drive)|\bunknown\b|\bunnamed\b|^driveway$|elementary driveway|^parking lot$|equestrian (loop )?trail|^potential trail|^pedestrian access$|ski loop|walking loop|horse/hiker|horse trail|horse spur|^sidewalk connection$|^\d+$|horseman trail|^water access$|^access$|hiking trail, |^.{0,40}\bsidewalk$", re.I)
FIX = [(r' \(Planned Road\)', ''), ('_', ' '), (r' \(Review\)', ''), (r'Traill\b', 'Trail'), (r'\bTroad\b', 'Road'), (r'^State Hwy ', 'State Highway '), (r'^State Rd ', 'State Road '), (r'^US Hwy ', 'US Highway '), (r'^Planned Path \((.*?)\)', r'\1'), (r'\bCc\b', 'CC'), (r'^(Encinitas) SM', r'\1 San Marcos'), (r' {2,}', ' ')]
new = subprocess.check_output(['git', 'diff', '--name-only', '--diff-filter=A', '6d66a364', '--', 'data/trails_user']).decode().split() + subprocess.check_output(['git', 'ls-files', '-o', '--exclude-standard', 'data/trails_user']).decode().split()
T = 0
for f in sorted(set(new)):
    D = json.load(open(f)); o = []
    for r in D:
        n = r['name']
        if DROP.search(n.replace(' (planned)', '')) and not re.search('bik', n, re.I): T += 1; continue
        for a, b in FIX: n = re.sub(a, b, n)
        r['name'] = n.strip(); o.append(r)
    if o: json.dump(o, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    else: os.remove(f)
print('removed', T)
