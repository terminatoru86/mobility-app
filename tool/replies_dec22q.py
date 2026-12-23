"""22 Dec 2026: Stanwood WA trails shapefile (request 26-178), Status = Existing only."""
import sys
X = sys.argv[1:]
from replies_dec22n import *
from replies_dec22 import dump
import geopandas as gpd
d = gpd.read_file('/tmp/aud/stan/27-178/t/StanwoodTrails/u/Trails.shp').to_crs(4326); d = d[(d.Status == 'Existing') & d.geometry.notna()]; print(d[['Type', 'Name', 'SurfaceTyp']].drop_duplicates().to_string())
R = uniq([((str(r.Name).strip() if r.Name else '') or 'Stanwood trail', 'Paved shared-use path' if r.SurfaceTyp == 'Paved' else 'Multi-use trail', g) for r in d.itertuples() for g in getattr(r.geometry, 'geoms', [r.geometry])]); print(len(R), sum(kmc([c[:2] for c in x[2].coords]) for x in R))
R = [(a, b, LineString([c[:2] for c in l.coords])) for a, b, l in R]
if 'LINES' in X: dump('stanwood_wa.json', 'stanwoodwa', R, 'City of Stanwood WA records request #26-178 (trails shapefile, status existing), Dec 2026')
