"""30 Dec 2026: Sevier County UT, KMZ files sent in the records reply: paved bike paths and the existing mountain bike trails. The Joe Town trails are left out (their folder says
"proposed alignments") and so is the Foothill Trail until the county says whether bicycles are allowed.   python3 tool/maps_dec30p.py <folder> [fit|write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30l.py')).read().split("\nS = 'City of Wheaton")[0]
exec(_h)
def kml(f):
    for m in re.findall(r'<Placemark.*?</Placemark>', open(sys.argv[1] + 'sevier/' + f, errors='ignore').read(), re.S):
        n = re.search(r'<name>(.*?)</name>', m, re.S)[1]; d = re.sub(r'<[^>]*>', ' ', m)
        for c in re.findall(r'<LineString>.*?<coordinates>(.*?)</coordinates>', m, re.S):
            yield n, re.sub(r'\s+', ' ', d), list(LineString([tuple(map(float, p.split(',')[:2])) for p in c.split()]).simplify(.00002).coords)
N = {'BIKE PATH ELSINORE TO CV': 'Elsinore - Central Valley Bike Path', 'BIKE PATH - CENTRAL BLVD': 'Central Boulevard Bike Path', 'BIKE PATH SEVIER TO CANDY MTN': 'Sevier - Candy Mountain Bike Path', 'BIKE PATH SEVIER TO ELSINORE': 'Sevier - Elsinore Bike Path',
     'BIKE PATH SALINA REDMOND': 'Salina - Redmond Bike Path'}
go('sevier_county_ut', 'Sevier County UT (KMZ files, records reply)', [(N.get(n, 'Sevier River Road Bike Path'), MU, l) for n, d, l in kml('paths.kml')] + [(n.replace('&amp;', '&'), MTB, l) for n, d, l in kml('mtb.kml') if 'Status Existing' in d])
