"""Bike racks, repair stations and lockers from map layers that cities, counties, regions, park districts and universities
publish themselves on ArcGIS, nationwide. Only layers that add places our packs did not have; a point closer than 15 m to a
rack (or repair station) already in the packs is left out, so nothing shows twice. -> data/city_bike_layers.json
    python3 tool/city_bike_layers.py"""
import json, re, math, os, sys, glob, gzip, hashlib, collections, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transit_bike_parking import get, num, tidy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'city_bike_layers.json')
S = lambda n, org, path: f'https://services{n}.arcgis.com/{org}/arcgis/rest/services/{path}'
R, F, L, M, H = 'rack', 'repair', 'lockers', 'moto', 'hub'
priv = lambda k: (lambda a: 'customers' if str(a.get(k) or '').strip().lower().startswith(('priv', 'limited')) else 'yes')
eq = lambda k, *v: (lambda a: str(a.get(k) or '').strip().lower() in v)
# (address, who publishes it, year, kind, name fields, spaces field, keep only if, access)
Q = [
 (S(5,'9s1YtFmLS0YTl10F','Cascadia_Mobility_Demand_Map_Layers_view/FeatureServer/0'),'Lane Council of Governments, OR','2024',R,'','',None,None),
 (S(6,'CNNo1rxoi1NqCYkY','Bike_racks_existing/FeatureServer/0'),'City of Flagstaff, AZ','2017',R,'Location','Capacity',None,priv('Owner')),
 ('https://webgis.rtcsnv.com/arcgis/rest/services/Web/HUB/FeatureServer/16','RTC of Southern Nevada','2026',R,'Property','Capacity',eq('Status','permanent'),priv('Property_Type')),
 ('https://gis.cstx.gov/csgis/rest/services/_OpenData/OpenData_PDS/MapServer/21','City of College Station, TX (CC BY)','2026',R,'Name_of_Business','',eq('Existing','yes','update'),priv('PropertyAccess')),
 (S('','qboYD3ru0louQq4F','COB_Transportation/FeatureServer/3'),'City of Bellingham, WA','2017',R,'','NUMBER_BIKES',None,None),
 ('https://maps.burlingtonvt.gov/arcgis/rest/services/Bike_Racks/MapServer/0','City of Burlington, VT','2026',R,'RackLocation','Capacity',eq('Status','existing'),None),
 (S(5,'2mOVdIcRtNH2JsSF','Bike_Racks_gdb/FeatureServer/0'),'City of Oklahoma City, OK','2024',R,'LOCATION','',None,lambda a: 'yes' if str(a.get('PUBLIC_OWNED')).upper()=='YES' else 'customers'),
 (S(9,'1SAyrvXTnvKfdFdr','Bike_Racks_Public_View_1/FeatureServer/0'),'City of Coronado, CA','2026',R,'Name','NumberOfSpaces',None,None),
 (S(5,'C0ejqMIMxJZHALms','Parks_and_Trails/FeatureServer/0'),'Carson City, NV','2023',R,'Name','Capacity',lambda a: 'gate' not in str(a.get('Notes')).lower(),None),
 (S('','OrM4sGBhxpl5PoQe','Bike_Racks_(Public)/FeatureServer/24'),'City of Westerville, OH','2026',R,'LOCATION','',None,lambda a: 'customers' if a.get('MAINT_BY')=='PRIV' else 'yes'),
 (S(1,'Sb0rgSd67ecLKIvl','Bike_Rack_Survey_2025/FeatureServer/6'),'City of Longmont, CO','2025',R,'Park_Name','BR_Capacity',eq('BR_yesno','yes'),None),
 (S(1,'Sb0rgSd67ecLKIvl','Bike_Rack_Survey_2025/FeatureServer/3'),'City of Longmont, CO','2025',F,'','',None,None),
 (S(7,'DbKiZP6rBmETqLvl','Bike_Racks/FeatureServer/0'),'City of Berwyn, IL','2018',R,'','',None,None),
 (S(2,'L81TiOwAPO1ZvU9b','Bike_Rack_Survey_Tool_2021_WFL1/FeatureServer/3'),'City of Grand Rapids, MI','2021',R,'','',None,None),
 (S(2,'L81TiOwAPO1ZvU9b','Bike_Repair_Stations/FeatureServer/0'),'City of Grand Rapids, MI','2023',F,'Location','',None,None),
 (S(2,'L81TiOwAPO1ZvU9b','Micromobility_Hub_Locations_1_5_2021/FeatureServer/0'),'City of Grand Rapids, MI','2025',H,'Site_Name','',eq('Ready_for_Service','yes'),None),
 (S(1,'5ly0cVV70qsN8Soc','ScooterCorrals1/FeatureServer/0'),'City of Milwaukee, WI','2025',H,'Location,At_Street','',None,None),
 (S(1,'5ly0cVV70qsN8Soc','2025_New_Scooter_Corrals/FeatureServer/0'),'City of Milwaukee, WI','2026',H,'OnStreet,AtStreet','',None,None),
 (S(1,'WHM6qC35aMtyAAlN','Boise_Micromobility/FeatureServer/0'),'City of Boise, ID','2026',H,'','',eq('Installed','yes'),None),
 (S(1,'WHM6qC35aMtyAAlN','Boise_Parks_Bike_Repair_Stations/FeatureServer/0'),'City of Boise, ID','2026',F,'Name','',eq('Status','active'),None),
 (S(2,'zLeajbicrDRLQcny','Micromobility_Corrals/FeatureServer/1'),'Atlanta DOT, GA','2026',H,'Location','',eq('OverallStatus','installed'),None),
 (S(2,'xJ0MjVdyImL1ajyn','BikeRacks0407update_WFL1/FeatureServer/6'),'City of Everett, MA','2026',R,'Name','',lambda a: 'Existing' in str(a.get('FolderPath')),None),
 (S(3,'9coHY2fvuFjG9HQX','DTP_Bike_Racks_VIEW/FeatureServer/0'),'Downtown Tucson, AZ (city GIS)','2018',R,'Street','',None,None),
 (S(2,'LvWGAAhHwbCJ2GMP','BikePath/FeatureServer/0'),'Lee County, FL','2025',R,'Park','',None,None),
 (S(6,'DrGScZoQYdX6yHyO','Bike_Racks/FeatureServer/0'),'City of South Haven, MI','2026',R,'','',None,None),
 (S(1,'ejcbAsQEUUGWEyzb','BFC_TaskForce/FeatureServer/1'),'City of Las Cruces, NM','2016',R,'','',None,None),
 (S(5,'ImL8oyfZuCxsvjaT','Bike_Rack_view/FeatureServer/0'),'City of Upper Arlington, OH','2026',R,'Location','',None,priv('Ownership')),
 ('https://arcweb1.ycpc.org/server/rest/services/OPEN_DATA/TRANSP_Bicycle_Parking/FeatureServer/0','York County Planning Commission, PA','2025',R,'Name','PARKING_SPACE_COUNT',None,priv('USE_TYPE')),
 ('https://gis2.marc2.org/Recreation/BikeRepairStands/MapServer/0'.replace('.org/','.org/arcgis/rest/services/'),'Mid-America Regional Council (Kansas City)','2026',F,'Name','',None,None),
 ('https://gis.trpdmn.org/traditional/rest/services/BikeRepair_Public_Viewing/FeatureServer/0','Three Rivers Park District, MN','2026',F,'ParkorRT','',lambda a: str(a.get('GeneralBikeRepairStatus') or 'Installed')=='Installed',None),
 ('https://maps.cityofmadison.com/Public/OPEN_DATA_TRANS/MapServer/34'.replace('/Public/','/arcgis/rest/services/Public/'),'City of Madison, WI','2026',F,'Description','',eq('Status','ex'),None),
 (S(2,'qvkbeam7Wirps6zC','Bicycle_Repair_Stations/FeatureServer/0'),'City of Detroit, MI','2026',F,'STATION_NAME','',lambda a: a.get('STATUS')=='Installed' and a.get('CITY')!='Windsor',None),
 (S(5,'hbtBppF7t3PpouVf','BikeFacilities/FeatureServer/5'),'City of Winter Springs, FL','2021',R,'','',lambda a: a.get('Status')=='Existing' and 'Rack' in str(a.get('Type')),None),
 (S(1,'dUkMSguHjSnNcU9J','BikeRacksSeptember282017a/FeatureServer/0'),'Land of Sky Regional Council, NC','2020',R,'','',None,None),
 (S(2,'XJ5Tb7dTYtAMoyYT','Ventura_County_Bike_Map_WFL1/FeatureServer/0'),'Ventura County, CA','2020',F,'Desc1','',lambda a: 'Repair' in str(a.get('TYPE')),None),
 (S(2,'XJ5Tb7dTYtAMoyYT','Ventura_County_Bike_Map_WFL1/FeatureServer/0'),'Ventura County, CA','2020',L,'Desc1','',lambda a: 'Locker' in str(a.get('TYPE')),None),
 (S(1,'dLpFH5mwVvxSN4OE','BikeFacilityPoints_gdb/FeatureServer/0'),'City of Fort Collins, CO','2026',F,'NAME','',lambda a: a.get('FACILITYTYPE')=='Fixit' and 'gone' not in str(a.get('NOTES')).lower(),None),
 (S(2,'Gypl21NmiWS1cM7h','BikeRepairFacilities/FeatureServer/0'),'Knoxville region bike program, TN','2025',F,'LocationName','',eq('Type','self repair station'),None),
 (S(3,'14Quuk5vKP0C7F87','Bike_Repair_Station/FeatureServer/0'),'Iowa Northland Regional COG','2025',F,'Name','',eq('Snippet','bike repair station'),None),
 (S('','KII0S5XRkpE66Ngk','Bike_Fixit_Stations_view/FeatureServer/0'),'City of Roanoke, VA','2023',F,'Comments','',eq('Status','active'),None),
 (S(8,'GqBcgxMu2QWgtftB','Bike_Repair_Stations/FeatureServer/0'),'NOACA (Cleveland region), OH','2026',F,'Name','',None,None),
 (S('','CHjpJeHqytL8t8op','FixitStation/FeatureServer/83'),'Metropolitan Area Planning Agency (Omaha)','2023',F,'Name','',None,None),
 (S(2,'fUAsosS8WXl3mXcn','Bike_Repair_Stations/FeatureServer/0'),'City of Norfolk, VA','2026',F,'Address','',eq('Type','bike repair station'),None),
 (S(5,'inY93B27l4TSbT7h','BikeRacks/FeatureServer/0'),'City of South San Francisco, CA','2019',R,'Address','Spaces',lambda a: a.get('Notes')!='TEST',None),
 (S(3,'x68DaqVkReQwi0Vd','Bike_Paths_WebApp/FeatureServer/1'),'City of San Clemente, CA','2021',R,'LOCATIONNAME','',None,None),
 ('https://gis2.arlingtontx.gov/agsext2/rest/services/Parks/ParksFurnishing/MapServer/2','City of Arlington, TX','2026',R,'ParkID','',None,None),
 (S(3,'aIpcLPHSEqH4LbLl','Public_Bike_Rack_Location_FLV/FeatureServer/0'),'City of Key West, FL','2026',R,'Location','No_of_spaces',eq('STATUS','active'),priv('Public_or_Private')),
 (S(3,'aIpcLPHSEqH4LbLl','Bicycle_Repair_Stations_FVL/FeatureServer/0'),'City of Key West, FL','2026',F,'LOCATION','',eq('REPAIR_TYPE','fixit_air'),None),
 (S(2,'djh8oO0rYU7YdX5J','Bike_Racks_St_Joseph/FeatureServer/0'),'Southwest Michigan Planning Commission','2024',R,'Location','Est_Capacity',None,None),
 (S(1,'Mg7DLdfYcSWIaDnu','Service_BicycleMap/FeatureServer/1'),'Lexington-Fayette, KY','2021',F,'Name','',None,None),
 (S(2,'QKs1u1Zs6RQO4G4r','BikeRacks2024/FeatureServer/0'),'City of Keene, NH','2024',R,'LOCATION','',None,None),
 (S(1,'Cx6nu3bxRHgwsm05','Fix_it_stations/FeatureServer/0'),'Cape Cod Commission, MA','2026',F,'Bike_Repair_Station_Location','',None,None),
 (S(2,'Zzhtlau4ccHkQgTu','Bike_Repair_Stations/FeatureServer/0'),'City of Gainesville, FL','2026',F,'Name','',None,None),
 (S(3,'VWf7eSyliwUVwOOY','BikeRack/FeatureServer/0'),'Town of Yountville, CA','2020',R,'Location','',None,None),
 (S(1,'I6XnrlnguPDoEObn','Bike_Repair_Stations/FeatureServer/0'),'Lancaster County, PA','2022',F,'Location','',None,None),
 (S(1,'GwaLJVJq0Y6voqEc','WMPO_Bicycle_Self_Repair_Stations/FeatureServer/16'),'Wilmington, NC','2025',F,'Location','',None,None),
 (S(7,'Kr1baS89p5maegub','CR_Bikeways/FeatureServer/1'),'Centre Region COG, PA','2026',F,'Title','',eq('Type','existing'),None),
 (S(8,'6DpVB0RW6grvN6M2','Bike_Repair_Stations_2020/FeatureServer/0'),'Fargo-Moorhead Metro COG','2025',F,'Location','',None,None),
 (S(1,'VthbbMDEQLq4F9GE','Fixit_Stations/FeatureServer/0'),'Papio-Missouri River NRD, NE','2025',F,'STATION_NAME','',eq('Status','installed'),None),
 (S(2,'QGGwkIa5t2mP1HtC','TST_Bike_Repair_Stations/FeatureServer/0'),'Tri-State Trails (Cincinnati)','2025',F,'RouteName','',eq('Confirmed','yes'),None),
 (S(8,'bJ7zMMbMv45WoBgc','BikeFixitStations/FeatureServer/0'),'Anchorage, AK bike map','2020',F,'','',None,None),
 (S(7,'bnoWk3lIexKWDb7k','BIKE_RACKS_view/FeatureServer/0'),'Village of Mount Prospect, IL','2025',R,'','',None,lambda a: 'customers' if 'PRIVATE' in str(a.get('LOCATION')) else 'yes'),
 (S(2,'hKwZvjnqryeqGRIt','Test_BICPED_WFL1/FeatureServer/1'),'Columbus Consolidated Government, GA','2025',R,'NearestBusiness','Capacity',lambda a: str(a.get('RackType')).startswith('Perm'),None),
 (S(2,'i4mrGZu1Isvl0rWt','BikeRacks/FeatureServer/0'),'City of Palm Desert, CA','2022',R,'','',None,None),
 (S(7,'tw1Lbqbml2quI9YZ','RUTGERS_Biking_Replacement/FeatureServer/1'),'Rutgers University, NJ','2026',R,'','Capacity',None,None),
 (S(7,'tw1Lbqbml2quI9YZ','RUTGERS_Biking_Replacement/FeatureServer/0'),'Rutgers University, NJ','2026',R,'','Capacity',None,None),
 ('https://arcgis-central.gis.vt.edu/arcgis/rest/services/vtcampusmap/AlternateTransportation/MapServer/1','Virginia Tech','2026',R,'name','maxpark',None,None),
 ('https://arcgis-central.gis.vt.edu/arcgis/rest/services/vtcampusmap/AlternateTransportation/MapServer/7','Virginia Tech','2026',F,'location','',None,None),
 (S(6,'xj2fNQwUFCYCWY8a','Bike_Racks/FeatureServer/0'),'Harvard University','2025',R,'BLD_Name','Capacity',lambda a: a.get('Coverage')!='Interior',None),
 (S(3,'SNEyrFWxwaiwo1KQ','BikeRacks/FeatureServer/0'),'University of Northern Iowa','2019',R,'','',None,None),
 (S(3,'vq5vGR4r1YX7ueLg','bike_rack_project_webmap/FeatureServer/0'),'California State University, Long Beach','2018',R,'','',eq('owner','csulb'),None),
 ('https://fm-gis-server.okstate.edu/server/rest/services/LandscapeServices/OsuStwBikeRack/MapServer/0','Oklahoma State University','2026',R,'','NoOfBikeParkingSpaces',lambda a: str(a.get('Status') or 'Active')=='Active',None),
 (S(3,'0IbpLwS460cn4psv','Bike_Racks/FeatureServer/0'),'The Evergreen State College, WA','2026',R,'','Rack_Capacity',None,None),
 (S(1,'NEfPUcqTuMvqwoCp','BIKE_AMENITIES/FeatureServer/0'),'University of Minnesota','2026',L,'LOC_DESC','CAPACITY',lambda a: 'locker' in str(a.get('AMENITY_TYPE')),None),
 (S(1,'NEfPUcqTuMvqwoCp','BIKE_AMENITIES/FeatureServer/0'),'University of Minnesota','2026',F,'LOC_DESC','',lambda a: 'Fix-it' in str(a.get('AMENITY_TYPE')),None),
 (S(2,'utBig56dGaw25bwu','Campus_Bike_Racks_2023_view/FeatureServer/15'),'Washington College, MD','2025',R,'Location','',None,None),
 (S('','ak2bo87wLfUpMrt1','BikeRacks2018/FeatureServer/0'),'University of Richmond, VA','2018',R,'','',None,None),
 (S(5,'Cu37bWw3PnkcZmcZ','Bike_Racks_and_Raised_Beds/FeatureServer/0'),'Butler University, IN','2023',R,'','',eq('Racks','plain','covered'),None),
 (S('','FvF9MZKp3JWPrSkg','Motorcycle_Parking/FeatureServer/0'),'Brigham Young University, UT','2019',M,'','',None,'customers'),
 ('https://gis.usf.edu/fmserver/rest/services/Campus_Transportation/Parking_Transportation/MapServer/5','University of South Florida','2026',M,'','',None,'customers'),
 (S(2,'LK3Npbr2SGIhQvrH','MotorcycleParking/FeatureServer/0'),'Idaho State University','2026',M,'','',None,'customers'),
 (S(2,'qRqOFxxnwUHOSocZ','Motorcycle_Parking_Points/FeatureServer/1'),'Skagit Valley College, WA','2019',M,'','',None,'customers'),
]
AM = {R: 'bicycle_parking', L: 'bicycle_parking', F: 'bicycle_repair_station', M: 'motorcycle_parking', H: 'small_electric_vehicle_parking'}
WORD = {R: 'Bike rack', L: 'Bike lockers', F: 'Bike repair station', M: 'Motorcycle parking', H: 'Bike and scooter parking'}
def main():
    have = collections.defaultdict(lambda: collections.defaultdict(list)); cell = lambda a, b: (round(a / .0002), round(b / .00025))
    def add(am, a, b): have[am][cell(a, b)].append((a, b))
    def near(am, a, b, m):
        i, j = cell(a, b); c = math.cos(math.radians(a)) * 111320
        return any(math.hypot((p - a) * 111320, (q - b) * c) < m for x in (-1, 0, 1) for y in (-1, 0, 1) for p, q in have[am].get((i + x, j + y), ()))
    own = 0
    for f in glob.glob(os.path.join(os.environ.get('PACKS') or os.path.join(ROOT, 'assets', 'osm', 'tiles'), 't_*.gz')):
        j = json.load(gzip.open(f)); rows = j if isinstance(j, list) else next(v for v in j.values() if isinstance(v, list))
        for r in rows:
            t = r[3] if isinstance(r[3], dict) else {}
            if t.get('amenity') in set(AM.values()) and not str(r[0]).startswith('usr/y'):
                own += 1
                for g in t.get('group') or [[r[1], r[2]]]: add(t['amenity'], g[0], g[1])
    for r in json.load(open(os.path.join(ROOT, 'data', 'transit_bike_parking.json'))): add('bicycle_parking', r[1], r[2])
    if own < 100000: raise SystemExit('the packs were not found: set PACKS=<folder with t_*.gz>')
    out = {}; tot = collections.Counter()
    for url, who, year, kind, nf, cf, keep, acc in Q:
        X = []; off = 0; n = collections.Counter()
        try:
            while True:
                j = get(url + '/query?' + urllib.parse.urlencode({'where': '1=1', 'outFields': '*', 'outSR': 4326, 'resultOffset': off, 'resultRecordCount': 1000, 'f': 'json'}))
                f = j.get('features', []); X += f; off += len(f)
                if not f or not (j.get('exceededTransferLimit') or len(f) == 1000): break
        except Exception as e: print('!!', who, url, str(e)[:90], flush=True); continue
        new = []
        for x in X:
            a = x['attributes']; g = x.get('geometry') or {}
            if g.get('points'): g = {'x': g['points'][0][0], 'y': g['points'][0][1]}
            if not isinstance(g.get('x'), (int, float)) or not (18 < g['y'] < 72 and -170 < g['x'] < -66): n['no place'] += 1; continue
            la, lo = round(g['y'], 6), round(g['x'], 6)
            if keep and not keep(a): n['not kept'] += 1; continue
            if near(AM[kind], la, lo, 15 if kind in (R, H, M) else 40): n['have it'] += 1; continue
            nm = tidy(' / '.join(re.sub(r'^Rack \d+ ', '', str(a[k]).split('\n')[0]).strip() for k in nf.split(',') if k and str(a.get(k) or '').strip().lower() not in ('', 'n/a', 'none', '<null>', 'null')))[:70].strip(' ,.')
            nm = re.sub(r'\s*\b(bike )?(repair|fix-?it)( station)?s?$', '', nm, flags=re.I) if kind == F else nm
            t = {'amenity': AM[kind], 'name': f'{WORD[kind]}, {nm}' if len(nm) > 2 else WORD[kind], 'operator': re.sub(r' \(CC BY\)| bike map', '', who), 'source': f'{who}, public map data ({year})'}
            if kind in (R, L): t['bicycle_parking'] = 'lockers' if kind == L else 'stands'
            ac = acc(a) if callable(acc) else acc
            t['access'] = 'customers' if kind == L else ac or 'yes'
            c = num(a.get(cf)) if cf else 0
            if c and c < 300 and kind in (R, L, M): t['capacity'] = str(c)
            if kind == L: t['description'] = f'Ask {t["operator"]} how to rent one.'
            elif ac == 'customers' and kind == R: t['description'] = 'On private property: for customers and visitors.'
            new.append((la, lo, t)); n['new'] += 1
        for la, lo, t in new:
            add(AM[kind], la, lo); i = 'usr/y' + hashlib.md5(f'{who}|{kind}|{la}|{lo}'.encode()).hexdigest()[:10]; out[i] = [i, la, lo, t]
        tot[kind] += len(new); print(who, '|', kind, '|', len(X), dict(n), '|', new[len(new)//2][2]['name'] if new else '', flush=True)
    json.dump(list(out.values()), open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('TOTAL', len(out), dict(tot), 'private', sum(r[3]['access'] == 'customers' for r in out.values()))
if __name__ == '__main__': main()
