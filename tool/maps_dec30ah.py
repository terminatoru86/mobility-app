"""30 Dec 2026: City of Johns Creek GA GIS (records release J000964-120326): bike facilities in service and public trails 8 ft or wider. Left out: the adopted bike corridor (a plan), sidewalks, crosswalks, private and park walking paths, under construction.
python3 tool/maps_dec30ah.py <folder> [write]"""
import sys, os
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps_dec30w.py')).read().split("\nR_ = lambda n, op")[0]
exec(_h)
G = '/home/claude/gq/jc/Bike/'
def rd(f):
    for r in gpd.read_file(G + f).to_crs(4326).itertuples():
        g = r.geometry
        if g is None or g.is_empty: continue
        for l in ([g] if g.geom_type == 'LineString' else g.geoms): yield r, [(c[0], c[1]) for c in l.coords]
S = 'City of Johns Creek GA GIS files (records release J000964-120326), Dec 2026'
go('johns_creek_ga', S, [(s_(r.RoadName), {'In Lane': 'Bike lane', 'Trail': MU}.get(s_(r.LaneType), RT), l) for r, l in rd('BikeFacilities.shp') if s_(r.RoadName) not in ('', 'nan', 'None') and s_(r.Status) == 'Active'])
go('johns_creek_ga_trails', S, [('', 'Side path', l) for r, l in rd('Sidewalk_Trails.shp') if r.Type == 'Trail' and r.BuildStatu == 'Existing' and r.Ownership == 'Johns Creek' and int(r.WidthFt or 0) >= 8], True)
