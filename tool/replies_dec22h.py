"""22 Dec 2026 (night): every bike layer of the public ArcGIS maps linked in the replies (also the layers of those maps the office did not point to).
Only existing facilities open to bicycles; a line already covered (>= 65 %) by what the app has is left out."""
import sys, json, gzip, glob
if len(sys.argv) < 2: sys.argv.append('x')
from replies_dec22 import *
from replies_dec21 import P, pts, bad
from replies_dec16 import rep
from shapely.geometry import LineString
from shapely.strtree import STRtree
LAY = json.load(open('/mnt/user-data/uploads/Downloads/mob_lay1.json'))
def lay(k):
    for x in LAY:
        if k in x['u']: return x
    raise KeyError(k)
G = lambda a, k: str(a.get(k) or '').strip()
T = lambda s: re.sub(r"\b(Us|Ne|Nw|Se|Sw|Sr|Cr)\b", lambda m: m[1].upper(), s.title().replace("'S", "'s")) if s.isupper() else s
CLS = {'I': 'Shared-use path (Class I)', 'II': 'Bike lane (Class II)', 'III': 'Bike route (Class III)', 'IV': 'Separated bikeway (Class IV)'}
def f_fl(a):
    t = G(a, 'TYPE').lower()
    if 'water' in G(a, 'SURFACE').lower() or 'paddl' in t or 'motor' in t or not re.search('bik|multi', t): return
    n = T(G(a, 'SEGMENT_NAME') or G(a, 'NAME')); s = G(a, 'MANAGING_SITE')
    if re.search('ohv|motorcycle|airboat|paddl|canoe', n, re.I): return
    if re.fullmatch(r'(\w+ )?(trail|loop|connector|boardwalk|path|unnamed|unknown)?', n, re.I) and s: n = f'{T(s)} - {n or "trail"}'
    return n or 'Florida trail', 'Paved shared-use path' if 'Paved (' in G(a, 'SURFACE') else 'Multi-use trail'
def slo(a):
    for k, l in (('ClassI', 'I'), ('ClassII', 'II'), ('ClassIII', 'III')):
        if G(a, k) == 'Existing': return G(a, 'BikewayNam') or 'San Luis Obispo County bikeway', CLS[l]
def hou(a):
    if G(a, 'HC_Status') == 'Existing' and G(a, 'HC_Class'): d = G(a, 'HC_Class').replace(' - HC', '')
    elif G(a, 'LC_Class'): d = G(a, 'LC_Class').replace(' - LC', '')
    else: return
    return T(G(a, 'Full_Name')) or 'Houston bikeway', G(a, 'Description') or {'Off-Street': 'Shared-use path', 'Dedicated On-Street': 'Bike lane'}.get(d, 'Shared on-street bikeway')
FC = {'BL': 'Bike lane', 'BBL': 'Buffered bike lane', 'PBL': 'Protected bike lane', 'SPL': 'Separated bike lane', 'SHRR': 'Shared lane (sharrows)', 'Sharrow': 'Shared lane (sharrows)', 'City BR': 'Signed bike route', 'SP': 'Shared-use path (sidepath)', 'ABL': 'Advisory bike lane'}
jac = lambda a: (T(G(a, 'NAME')) or 'Jackson County trail', 'Mountain bike trail' if re.search('flow|mountain|mtb', G(a, 'FACILITYTYPE') + G(a, 'TrailType'), re.I) else 'Shared-use path') if (G(a, 'ROADCYCLE') == 'Yes' or G(a, 'MTBCYCLE') == 'Yes' or re.search('multi|bik', G(a, 'TrailType') + G(a, 'FACILITYTYPE'), re.I)) and G(a, 'MOTORCYCLE') != 'Yes' else None
fix = lambda n, l: (lambda a: (n, l))
nm = lambda k, d, l: (lambda a: (T(G(a, k)) or d, l))
def fish(a):
    if G(a, 'TYPE_') not in ('MUL_USE_TR', 'PATHWAY', 'BIC_TRAIL', 'BIC_LANE') or G(a, 'TRAIL_USE') == 'PED' or re.search('concrete.*4', G(a, 'SURF_TYPE'), re.I): return
    return next((T(G(a, k)) for k in ('TRAIL_NAME', 'NAME', 'STREET', 'ROAD') if G(a, k)), 'Fishers multi-use trail'), 'Bike lane' if G(a, 'TYPE_') == 'BIC_LANE' else 'Shared-use path'
WAU = {'SUP': 'Shared-use path', 'BL1': 'Bike lane', 'BL2': 'Bike lane', 'MSR': 'Marked shared roadway', 'MBT': 'Mountain bike trail', 'PS': 'Paved shoulder'}
wau = lambda a: (G(a, 'Name') or 'Wausau area bikeway', WAU.get(G(a, 'Bike_Facility_1')) or 'Signed bike route') if G(a, 'Bike_Facility_1') in WAU or G(a, 'Signed_Bike_Route') == 'Y' else None
SV = lambda who: f'{who} public GIS (map linked in the records reply), Dec 2026'
# 22 Dec inspection: features to leave out although their layer calls them existing (planned, private, closed, not for bicycles)
J1 = lambda a: json.dumps(a)
BAD = {'pinellas_fl_gis': lambda a: 'PLANNED' in G(a, 'FACSUBCATEGORY').upper(),
 'ellensburg_wa_gis': lambda a: G(a, 'Type') in ('Future', 'Other') or G(a, 'Status') == 'Planned' or re.search('private', G(a, 'OWNER'), re.I) or re.search('^pedestrian', G(a, 'USERS'), re.I),
 'monett_mo': lambda a: 'future' in G(a, 'Comments').lower(),
 'loveland_co': lambda a: 'Proposed' in J1(a),
 'iron_belle_biking_mi': lambda a: re.search('undeveloped|proposed', G(a, 'seg_name') + G(a, 'descriptio'), re.I),
 'rio_grande_valley_tx': lambda a: 'PLANNED' in G(a, 'CONDITION').upper(),
 'fishers_in': lambda a: re.search('private|assn|propos|hse', G(a, 'TRAIL_OWNE'), re.I),
 'castle_pines_co': lambda a: re.search('assoc|hoa|llc|inc|private|homeowner|partners', G(a, 'Ownership'), re.I),
 'san_juan_capistrano_ca': lambda a: G(a, 'OWNER') == 'PVT',
 'carver_county_mn': lambda a: not re.search('regional trail|bike|hwy|highway|connector|lrt|parkway trail', G(a, 'Name'), re.I),
 'westchester_ny': lambda a: G(a, 'USES') in ('pedestrian', 'hiking'),
 'douglas_county_wa': lambda a: re.search('Douglas Creek|Japanese', G(a, 'TrailName')),
 'san_marcos_tx': lambda a: G(a, 'Facility') == 'None',
 'arlington_heights_il': lambda a: re.search('planned|removed', G(a, 'CLASSIF'), re.I) or G(a, 'ANNO_NAME') == 'Private'}
NOT = re.compile(r'\b(proposed|planned|future|closed|undeveloped)\b|\bATV\b|Big Cypress Bend Boardwalk', re.I)
# file, source, {layer: rule}, kind
R = [
 ('florida_dep_trails', SV('Florida DEP Office of Greenways and Trails'), {'OGT/MapServer/3': f_fl}),
 ('san_bernardino_county_ca', SV('San Bernardino County Transportation Authority CA'), {'Bike_Transit_Facilities/FeatureServer/1': lambda a: (T(G(a, 'Path')) or 'San Bernardino County bikeway', CLS[G(a, 'Class')]) if G(a, 'Class') in CLS else None}),
 ('iron_belle_biking_mi', SV('Michigan DNR (Iron Belle Trail)'), {'Iron_Belle_Trail/FeatureServer/0': lambda a: ('Iron Belle Trail - ' + G(a, 'seg_name'), 'Signed bike route' if 'On-road' in G(a, 'descriptio') else 'Shared-use path') if re.match('[23] - Existing', G(a, 'type')) else None}),
 ('madison_area_wi', SV('City of Madison and Madison Area MPO WI'), {'OPEN_DATA_TRANS/MapServer/11': lambda a: (G(a, 'Pri_Name') or 'Madison area path', 'Shared-use path') if G(a, 'Status') == 'EX' and G(a, 'Off_Type') not in ('WS', 'CTO', 'CTT', 'CTC') else None, 'BicycleMap_Pro/MapServer/13': nm('Pri_Name', 'Madison area recreation bike route', 'Recreation bike route')}),
 ('palm_beach_county_fl', SV('Palm Beach TPA FL'), {'Bicycle_Facility/FeatureServer/0': lambda a: (next((T(G(a, k)) for k in ('road_name', 'roadway', 'name', 'street', 'road') if G(a, k)), 'Palm Beach County bikeway'), {'Designated': 'Bike lane', 'Paved Shoulder': 'Paved shoulder', 'Sharrow': 'Shared lane (sharrows)', 'Buffered': 'Buffered bike lane', 'Separated': 'Separated bike lane'}[G(a, 'facility_existing')]) if G(a, 'facility_existing') not in ('', 'No Facility') else None}),
 ('meprd_mo_il', SV('Metro East Park and Recreation District'), {'s8poYNjk231mfH3e': lambda a: (G(a, 'TrailName') or 'Metro East trail', {'Bike Trail': 'Shared-use path', 'Shared Road': 'Shared road'}.get(G(a, 'TrailType'), G(a, 'TrailType'))) if G(a, 'Status') == 'Existing' and 'ik' in G(a, 'TrailType') + ('ik' if G(a, 'TrailType') == 'Shared Road' else '') and G(a, 'TrailType') != 'Walking Trail' else None}),
 ('slo_county_ca', SV('San Luis Obispo County CA'), {'Existing_Bikeways2021': slo, 'PasoRoblesBikeways2019': lambda a: (T(G(a, 'LOCATION')) or 'Paso Robles bikeway', CLS[{'1': 'I', '2': 'II', '3': 'III'}[G(a, 'CLASS')]]) if G(a, 'PROP_EXIST') == 'E' and G(a, 'CLASS') in '123' else None}),
 ('tallahassee_trails_fl', SV('Tallahassee-Leon County FL'), {'Trail_Inventory': lambda a: (G(a, 'name') or 'Tallahassee trail', 'Shared-use path' if G(a, 'roadcycle') == 'Yes' else 'Mountain bike / multi-use trail') if G(a, 'status').lower() in ('open', 'existing', 'exisitng') and 'Yes' in (G(a, 'mtbcycle'), G(a, 'roadcycle')) and G(a, 'motorcycle') != 'Yes' else None, 'TLC_OverlayBikeTallahasseeFacilities_D_WM/MapServer/6': nm('NAME', 'Tallahassee', 'Paved shoulder')}),
 ('nys_bike_routes_wny', SV('GBNRTC and New York State DOT'), {'NYS_Bicycling_Routes': lambda a: (G(a, 'FullName'), 'Signed bike route')}),
 ('houston_tx', SV('City of Houston TX'), {'Existing_Programmed_HC': hou, 'Bikeways_Existing_LC': hou}),
 ('rio_grande_valley_tx', SV('Rio Grande Valley MPO TX'), {'Caracara': lambda a: (G(a, 'TRAIL_NAME') or 'Caracara Trails', 'Shared-use path' if 'Trail' in G(a, 'Route_Type') else 'Signed bike route') if G(a, 'Status') == 'EXISTING' and 'Padd' not in G(a, 'Route_Type') and G(a, 'SURFACE') != 'Water' else None,
   'ActiveTranspoFacWeb_gdb/FeatureServer/2': lambda a: (T(G(a, 'ST_NAME_1')) or 'Rio Grande Valley bikeway', {'Sharrow': 'Shared lane (sharrows)', 'Cycle-Track': 'Cycle track'}.get(G(a, 'FAC_TYPE'), 'Bike lane')), 'ActiveTranspoFacWeb_gdb/FeatureServer/0': lambda a: (G(a, 'Name_1') or 'Hike and bike trail', 'Shared-use path') if not re.search('walk|nature|track|jog', G(a, 'Name_1'), re.I) else None}),
 ('jackson_county_or_trails', SV('Jackson County OR'), {'Trails_and_Paths': jac, 'OpenData/Transportation/MapServer/5': lambda a: (T(G(a, 'STREETNAME')) or 'Jackson County bikeway', {'On-Street': 'On-street bike route', 'Bike Lanes': 'Bike lane', '3 Foot Plus Shoulders': 'Paved shoulder', 'Multi Use Path': 'Shared-use path', 'Mountain Bike': 'Mountain bike trail', 'Sharrows': 'Shared lane (sharrows)'}.get(G(a, 'LANE_TYPE'), 'Shared lane')) if G(a, 'STAGE') == 'Complete' and 'Interstate' not in G(a, 'STREETNAME') else None}),
 ('fishers_in', SV('City of Fishers IN'), {'maps.fishers.in.us/arcgis/rest/services/Paths': fish, 'Trail_Routes/MapServer/0': lambda a: (next((G(a, k) for k in ('NAME', 'Name', 'ROUTE', 'Route') if G(a, k)), 'Fishers trail route'), 'Shared-use path')}),
 ('davis_county_ut', SV('Davis County UT'), {'TrailswithDescription': lambda a: (G(a, 'TrailName') or 'Davis County trail', 'Bike lane' if G(a, 'BikeLane') == 'Y' else 'Shared-use path' if G(a, 'TrailSurfaceType') in ('Asphalt', 'Concrete') else 'Multi-use trail') if G(a, 'TrailStatus') == 'Active' and G(a, 'BikingAllowed') == 'Y' and G(a, 'OffRoadVehiclesAllowed') != 'Y' else None}),
 ('fort_collins_co', SV('City of Fort Collins CO'), {'dLpFH5mwVvxSN4OE/arcgis/rest/services/BikeFacilities': lambda a: (T(G(a, 'STRNAME')) if G(a, 'STRNAME') and not G(a, 'STRNAME').startswith('None') else 'Fort Collins bikeway', FC[G(a, 'EXISTINGFACILITY')]) if G(a, 'EXISTINGFACILITY') in FC and G(a, 'BUILTSTATUS') == 'BUILT' else None, 'dLpFH5mwVvxSN4OE/arcgis/rest/services/Trails': lambda a: (T(G(a, 'NAME')) if G(a, 'NAME') not in ('', 'NONE') else 'Fort Collins trail', 'Shared-use path' if G(a, 'SURFACE') == 'Hard' else 'Multi-use trail') if G(a, 'BIKEUSE') == 'Yes' else None,
   'Trails_NotCity': lambda a: (T(G(a, 'NAME')) if G(a, 'NAME') not in ('', 'NONE') else 'Fort Collins area trail', 'Shared-use path' if G(a, 'SURFACE') == 'Hard' else 'Multi-use trail') if G(a, 'BIKEUSE') == 'Yes' else None}),
 ('san_marcos_tx', SV('City of San Marcos TX'), {'Bicycle_Facilities/FeatureServer/1': lambda a: (G(a, 'Location') or 'San Marcos bikeway', {'Sharrow': 'Shared lane (sharrows)', 'Dedicated Lane': 'Bike lane', 'Shared Use Path': 'Shared-use path', 'Dedicated and Buffered Lane': 'Buffered bike lane', 'Protected Lane': 'Protected bike lane'}.get(G(a, 'FacilityType'), 'Protected bike lane')) if G(a, 'FacilityType') not in ('', 'Conflict Zone', 'Other') else None,
   'Bicycle_Routes/FeatureServer/2': lambda a: (T(G(a, 'Location')) or 'San Marcos bike route', 'Shared-use path' if G(a, 'Type') in ('Off Road', 'Trail') else 'Paved shoulder' if G(a, 'Type') == 'Wide Shoulder' else 'On-street bike route'), 'Park_Trails/FeatureServer/5': lambda a: (G(a, 'NAME') or 'San Marcos park trail', 'Hike and bike trail') if 'Bike' in G(a, 'TYPE') and G(a, 'OPENSTATUS') != 'Closed' else None}),
 ('henderson_nv_trails', SV('City of Henderson NV'), {'OpenDataRecreation/MapServer/2': lambda a: (T(G(a, 'NAME')) or 'Henderson trail', 'Shared-use path' if G(a, 'TYPE') == 'PAVED' else 'Multi-use trail') if G(a, 'RTC_STATUS') != 'PL' and re.search('CYCL', G(a, 'TRAIL_USE')) else None, 'OpenDataRecreation/MapServer/3': lambda a: (T(G(a, 'NAME')) or 'Henderson bikeway', {'BUFFERED': 'Buffered bike lane', 'SHARROW': 'Shared lane (sharrows)', 'SEPARATED': 'Separated bike lane', 'ELEVATED CYCLE TRACK': 'Cycle track'}.get(G(a, 'BIKE_TYPE2'), 'Bike lane'))}),
 ('stearns_county_mn', SV('Stearns County MN'), {'ParksSummer/MapServer/15': lambda a: (G(a, 'NAME') or G(a, 'TRAIL_NAME') or G(a, 'PARK_NAME') + ' trail', 'Mountain bike trail' if 'Mountain' in G(a, 'SUM_USE') else 'Multi-use trail') if 'Biking' in G(a, 'SUM_USE') and G(a, 'Status') in ('Active', 'Active Not County', 'Active/Clearwater', 'OutsideCounty') else None, 'ParksSummer/MapServer/1': lambda a: (G(a, 'NAME') or 'City trail', 'Shared-use path')}),
 ('marysville_oh', SV('City of Marysville OH'), {'Pedestrian_Paths_Public': lambda a: ('Marysville bike path' if G(a, 'type') == 'bikepath' else 'Marysville trail', 'Shared-use path') if G(a, 'type') in ('bikepath', 'trail') else None}),
 ('seminole_county_fl_trails', SV('Seminole County FL'), {'NbEF7l0gBsrypoec': lambda a: (G(a, 'Name') or 'Seminole County trail', 'Shared-use path' if G(a, 'Surface') == 'Paved' else 'Multi-use trail') if G(a, 'TrailType') in ('Multi-Use', 'Biking', 'City') and G(a, 'Surface') != 'Boardwalk' else None}),
 ('loveland_co', SV('City of Loveland CO'), {'Bikeways/MapServer/3': nm('FULLSTNAME', 'Loveland bike lane', 'Bike lane'), 'Bikeways/MapServer/1': nm('FULLSTNAME', 'Loveland buffered bike lane', 'Buffered bike lane'), 'Bikeways/MapServer/2': nm('FULLSTNAME', 'Loveland bike route', 'Bike route'), 'layers/RecTrail': fix('Loveland Recreation Trail', 'Shared-use path')}),
 ('genesee_county_mi_legacy', SV('Genesee County MI (Legacy Trail)'), {'Legacy_Trail_Map': lambda a: (G(a, 'NAMELOCAL') or G(a, 'LegTrail'), 'Shared-use path') if G(a, 'STATUS') == 'Existing' and G(a, 'TRAILTYP') != 'Sidewalk' else None}),
 ('lakewood_co_area', SV('City of Lakewood CO (facilities of nearby agencies)'), {'Existing_Bike_Facilities/FeatureServer/2': lambda a: (G(a, 'Name') or G(a, 'Manager') + ' bikeway', {'Shared Use Trail': 'Shared-use path', 'Shared Road Markings': 'Shared lane (sharrows)', 'Neighborhood Bikeway': 'Neighborhood bikeway'}.get(G(a, 'FacilityType'), G(a, 'FacilityType').capitalize()) or 'Bikeway'), 'Existing_Bike_Facilities/FeatureServer/3': lambda a: (G(a, 'Name') + ' Trail', 'Shared-use path')}),
 ('lincoln_ne_onstreet', SV('City of Lincoln NE'), {'BikeLayers/MapServer/5': lambda a: (T(G(a, 'Street_Nam')) or 'Lincoln bike route', (G(a, 'Fac_Type') or 'Bike route').capitalize())}),
 ('arlington_heights_il', SV('Village of Arlington Heights IL'), {'AGOL_VAH_Project/MapServer/3': lambda a: (G(a, 'ANNO_NAME') or 'Arlington Heights bikeway', 'Village bike route') if G(a, 'Descriptio').startswith('Existing') else None, 'AGOL_VAH_Project/MapServer/4': lambda a: (G(a, 'FACNAME') or 'Regional trail', {'Bike Route': 'Bike route', 'Bike Lane': 'Bike lane'}.get(G(a, 'FACTYPE'), 'Shared-use path')) if G(a, 'STATUS') == 'Existing' else None}),
 ('carver_county_mn', SV('Carver County MN'), {'Open_Data_Trail_Routes': lambda a: (G(a, 'Name'), 'Recreation trail route') if G(a, 'Trail_Type') != 'Proposed' and not re.search('pedestrian|walk', G(a, 'Description'), re.I) else None}),
 ('rancho_mirage_ca', SV('City of Rancho Mirage CA'), {'RanchoMirage_GeneralPlan_2017_PublicData/FeatureServer/11': lambda a: ('Rancho Mirage bikeway', CLS['II']) if 'Existing' in G(a, 'BikeClass') else None}),
 ('janesville_wi_hub', SV('City of Janesville WI'), {'OpenDataHub/FeatureServer/21': lambda a: (G(a, 'Name') or 'Janesville bikeway', 'Bike lane' if G(a, 'Type') == 'Bike Lane' else 'On-street bike route'), 'OpenDataHub/FeatureServer/20': lambda a: (G(a, 'Name') or 'Janesville trail', 'Shared-use path' if G(a, 'Surface') == 'Paved' else 'Multi-use trail')}),
 ('la_mesa_ca', SV('City of La Mesa CA'), {'iYP51zxNr6TITn6r': lambda a: (G(a, 'RD20FULL') or 'La Mesa bikeway', {'Bike Lane': CLS['II'], 'Bike Route': CLS['III']}.get(G(a, 'Route_Clas'), CLS['IV']))}),
 ('portland_tx', SV('City of Portland TX'), {'PortlandAll_WFL1/FeatureServer/20': lambda a: (G(a, 'Road_1') or 'Portland trail', 'Shared-use path') if G(a, 'status') == 'existing' and 'trail' in G(a, 'Recommenda').lower() else None}),
 ('wausau_wi', SV('Wausau Area MPO WI'), {'MPO_BIKE_MAP_WFL1/FeatureServer/11': wau, 'MPO_BIKE_MAP_WFL1/FeatureServer/30': wau}),
 ('westchester_ny', SV('Westchester County NY'), {'Existing_WC_Trail_System': lambda a: (T(G(a, 'NAME')), {'PATHEXST': 'Shared-use path', 'ROUTEXST': 'On-road bike route', 'SLDREXST': 'Wide shoulder'}[G(a, 'STATUS')]) if G(a, 'STATUS').endswith('EXST') and G(a, 'TYPE') != 'sidewalk' and 'Aqueduct' not in G(a, 'NAME') else None}),
 ('sherman_tx', SV('City of Sherman TX'), {'HikeBike_Trails': lambda a: (G(a, 'NAME') + ' trail', 'Hike and bike trail') if G(a, 'STATUS') == 'Existing' else None}),
 ('sheridan_wy', SV('City of Sheridan WY'), {'Parks_UtilityViewer/MapServer/4': lambda a: (G(a, 'NAME') or 'Sheridan pathway', 'Bike lane' if 'Lane' in G(a, 'TRAILTYPE') else 'Shared-use path') if re.search('Bike|Bridge', G(a, 'TRAILTYPE')) else None}),
 ('castle_pines_co', SV('City of Castle Pines CO'), {'Parks_Trails_BikeLanes': lambda a: (G(a, 'TRAIL_NAME') or 'Castle Pines trail', 'Shared-use path') if G(a, 'SURFACE') == 'Paved' and not re.search('sidewalk|walk', json.dumps(a).lower()) else None}),
 ('ellensburg_wa_gis', SV('City of Ellensburg WA'), {'Ellensburg_NonMotorized_Plan/FeatureServer/0': lambda a: (next((G(a, k) for k in ('Name', 'NAME', 'Street', 'STREET') if G(a, k)), 'Ellensburg bike route'), 'Bike route'), 'Ellensburg_NonMotorized_Plan/FeatureServer/1': lambda a: (next((G(a, k) for k in ('Name', 'NAME') if G(a, k)), 'Ellensburg trail'), 'Shared-use path')}),
 ('blair_ne', SV('City of Blair NE'), {'Transportation_(public)/FeatureServer/34': lambda a: (G(a, 'TRAILNAME') or 'Blair trail', {'Class I': 'Shared-use path', 'Class II': 'Bike lane', 'Share-the-Road': 'Shared road'}[G(a, 'Class')]) if G(a, 'status') == 'existing' and G(a, 'Class') in ('Class I', 'Class II', 'Share-the-Road') else None}),
 ('douglas_county_wa', SV('Douglas County WA'), {'Trails_view': lambda a: (G(a, 'TrailName') or 'Douglas County trail', 'Shared-use path')}),
 ('missouri_city_tx', SV('City of Missouri City TX'), {'6vRbgYSxztFGZwla': lambda a: (G(a, 'Name'), 'Shared-use path') if G(a, 'Name') and not re.search('cart|golf|jog', G(a, 'Name') + G(a, 'PROJECT'), re.I) else None}),
 ('san_juan_capistrano_ca', SV('City of San Juan Capistrano CA'), {'BikewaysTrails_Hosted/FeatureServer/1': lambda a: (T(G(a, 'NAME')) or 'San Juan Capistrano trail', 'Multi-use trail') if G(a, 'STATUS') == 'ACT' and 'Bike' in G(a, 'MODE') else None}),
 ('west_jordan_ut', SV('West Jordan City UT'), {'WJ_Trails_Existing': lambda a: (G(a, 'PrimaryNam') or 'West Jordan trail', 'Bike lane' if 'Lane' in G(a, 'CartoCode') else 'Shared-use path')}),
 ('heber_city_ut', SV('Heber City UT'), {'OaQlLqKJW3ki0q5w': lambda a: (G(a, 'NAME') if G(a, 'NAME') not in ('', 'Multiuse') else 'Heber City multiuse trail', 'Shared-use path' if G(a, 'TRAILTYPE') == 'PVD' else 'Multi-use trail') if G(a, 'STATUS') == 'ACT' and G(a, 'TRAILTYPE') != 'SDW' else None}),
 ('cherry_hill_nj', SV('Township of Cherry Hill NJ'), {'CherryHill_Existing_Bikeways': lambda a: (next((T(G(a, k)) for k in ('Name', 'NAME', 'ROAD', 'Street') if G(a, k)), 'Cherry Hill bikeway'), 'Bikeway'), 'CherryHill_BicycleTrails': lambda a: (next((T(G(a, k)) for k in ('Name', 'NAME') if G(a, k)), 'Cherry Hill bicycle trail'), 'Bicycle trail')}),
 ('fridley_mn', SV('City of Fridley MN'), {'trails_paths': lambda a: ('Fridley trail', 'Shared-use path') if G(a, 'status') == 'CURRENT' and G(a, 'class') and 'idewalk' not in G(a, 'class') + G(a, 'type_width') else None}),
 ('fife_wa_gis', SV('City of Fife WA'), {'Bike_Lane_Fife': lambda a: (next((T(G(a, k)) for k in ('Street', 'STREET', 'Name', 'NAME') if G(a, k)), 'Fife bike lane'), 'Bike lane')}),
 ('monett_mo', SV('City of Monett MO'), {'JlLHmG5HZMZKIiLr': fix('Monett Greenway Trail', 'Shared-use path')}),
 ('washington_ut', SV('Washington City UT'), {'Parks_and_Trails_View': lambda a: jac(a) and (T(G(a, 'NAME')) or 'Washington City trail', jac(a)[1])}),
 ('steamboat_springs_co_gis', SV('City of Steamboat Springs CO'), {'ParksAndRec/TrailsAll': lambda a: (G(a, 'TrailName') or 'Steamboat trail', 'Shared-use path' if G(a, 'SurfaceType') in ('Concrete', 'Asphalt', 'Paved') else 'Mountain bike / multi-use trail') if 'Bike' in G(a, 'PermittedUsers') and G(a, 'TrailStatus') == 'Open' else None}),
 ('rome_floyd_ga', SV('Rome-Floyd County GA'), {'nV67H1IJR8GS6SAA/arcgis/rest/services/Trails/FeatureServer/6': fix('Heritage Trail System', 'Shared-use path'), 'nV67H1IJR8GS6SAA/arcgis/rest/services/Trails/FeatureServer/0': fix('Simms Mountain Trail', 'Rail trail')}),
 ('pinellas_fl_gis', SV('Pinellas County FL'), {'TrailandPaths': lambda a: (G(a, 'NAME') or G(a, 'LOCALNAME') or 'Pinellas County bikeway', 'Shared-use path' if 'TRAIL' in G(a, 'FACSUBCATEGORY').upper() else 'Bike lane')}),
 ('lakeway_tx', SV('City of Lakeway TX'), {'Multimodal_Network/FeatureServer/4': fix('Lakeway trail', 'Hike and bike trail')}),
]
kmc = lambda l: sum(math.hypot((b[0] - a[0]) * 111.32 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110.57) for a, b in zip(l, l[1:]))
class Grid:
    """points of kept lines every ~8 m, in 0.0002 deg cells"""
    def __init__(s): s.c = collections.defaultdict(list)
    @staticmethod
    def pts(l, step=.00008): n = max(3, int(l.length / step)); return [(p.x, p.y) for p in (l.interpolate(i / n, normalized=True) for i in range(n + 1))]
    def add(s, l):
        for x, y in Grid.pts(l): s.c[(int(x / .0002), int(y / .0002))].append((x, y))
    def cover(s, l, r=.00011):
        P = Grid.pts(l, .0002); h = 0
        for x, y in P:
            a, b = int(x / .0002), int(y / .0002); k = math.cos(math.radians(y))
            h += any(((x - u) * k) ** 2 + (y - v) ** 2 < r * r for i in (-1, 0, 1) for j in (-1, 0, 1) for u, v in s.c.get((a + i, b + j), ()))
        return h / len(P)
def uniq(rows, other=()):
    """longest first; a line >= 85 % within ~12 m of a longer one (or of another file of this run) is a duplicate"""
    if not rows: return rows
    bx = [r[2].bounds for r in rows]; B = (min(b[0] for b in bx), min(b[1] for b in bx), max(b[2] for b in bx), max(b[3] for b in bx)); g = Grid()
    for l in other:
        b = l.bounds
        if b[0] < B[2] and b[2] > B[0] and b[1] < B[3] and b[3] > B[1]: g.add(l)
    out = []
    for r in sorted(rows, key=lambda r: -r[2].length):
        if kmc(list(r[2].coords)) < .003 or g.cover(r[2]) >= .85: continue
        out.append(r); g.add(r[2])
    return out
def lines():
    mine = {f for f, *_ in R}; cells = set()
    for x in LAY:
        if x['g'] == 'Polyline':
            for a, g in x['F']:
                for p in g or []:
                    if p: cells.add((int(p[0][0] * 10), int(p[0][1] * 10)))
    cells = {(a + i, b + j) for a, b in cells for i in (-1, 0, 1) for j in (-1, 0, 1)}; own = []
    def addl(l):
        if len(l) > 3 and (int(l[1] * 10), int(l[0] * 10)) in cells: own.append(LineString(list(zip(l[1::2], l[::2]))))
    for r in json.load(gzip.open('/tmp/aud/trails.json.gz')):
        if r['kind'] in ('bicycle', 'mtb'): [addl(l) for l in r['lines']]
    for f in glob.glob('/home/claude/mob2/data/trails_user/*.json'):
        if f.split('/')[-1][:-5] not in mine: [addl(l) for r in json.load(open(f)) for l in r['lines']]
    tot = 0; own2 = []; T1 = STRtree(own)
    for f, src, rules in R:
        rows = []; had = 0; seen = set(); miss = collections.Counter()
        for k, fn in rules.items():
            try: x = lay(k)
            except KeyError: print('   MISSING LAYER', f, k); continue
            for a, g in x['F']:
                try: v = fn(a)
                except KeyError as e: miss[str(e)] += 1; continue
                if not v or not g or NOT.search(v[0]) or (f in BAD and BAD[f](a)): continue
                v = (v[0] if v[0].strip().lower() not in ('nan', 'none', '<null>', '') else 'Bikeway', v[1])
                for p in g:
                    q = [c[:2] for c in p if isinstance(c[0], (int, float))]
                    if len(q) < 2: continue
                    l = LineString(q); 
                    if l.length == 0 or l.wkb in seen: continue
                    seen.add(l.wkb); n = max(3, min(12, int(l.length / .002)))
                    c = sum(any(T1.geometries[j].distance(z) < .0003 for j in T1.query(z.buffer(.0003))) for z in (l.interpolate((i + .5) / n, normalized=True) for i in range(n))) / n
                    if c >= .65: had += kmc(q); continue
                    rows.append((*v, l))
        rows = uniq(rows, own2); own2 += [r[2] for r in rows]
        d = sum(kmc(list(r[2].coords)) for r in rows); tot += d; print(f, 'new', round(d, 1), 'had', round(had, 1), len(rows), collections.Counter(r[1] for r in rows).most_common(4), dict(miss) or '')
        if 'LINES' in sys.argv and d > .5: dump(f + '.json', f.replace('_', ''), rows, src)
    print('TOTAL new km', round(tot))
def points():
    def go(k, key, src, f):
        n = 0
        for i, (a, g) in enumerate(lay(k)['F']):
            t = f(a)
            if t and g and isinstance(g[0], (int, float)): P(key, f'{k}{i}', g[1], g[0], {k2: v for k2, v in t.items() if v not in (None, '', '0')}); n += 1
        print(key, n)
    cap = lambda v: str(int(float(v))) if re.fullmatch(r'\d+(\.0+)?', str(v or '')) and 0 < float(v) < 400 else None
    S = SV('City of Lincoln NE'); go('BikeLayers/MapServer/0', 'lincolnne', S, lambda a: rack(S, 'Bike rack' + (f" - {G(a, 'GeneralLoc')}" if G(a, 'GeneralLoc') else ''), capacity=cap(a.get('Capacity_Real'))) if G(a, 'LifeCycleStatus') != 'Retired' and G(a, 'CurrentUseStatus') != 'Removed' else None)
    S = SV('Cape Cod Commission MA'); go('Bike_Rack_Inventory_public', 'capecodma', S, lambda a: rack(S, f"Bike rack - {G(a, 'Location')}"[:90].rstrip(' -'), capacity=cap(a.get('NumberSpaces'))))
    S = SV('Tallahassee-Leon County FL'); go('Bike_Parking_View', 'tallahasseefl', S, lambda a: rack(S, G(a, 'Name') or 'Bike rack', capacity=cap(a.get('Bike_Spaces_Count'))) if G(a, 'Status') in ('Active', '') else None)
    go('Bike_Repair_Station_View', 'tallahasseefl', S, lambda a: rep(S, G(a, 'Name') or None) if G(a, 'Status') in ('Active', '') else None)
    S = SV('GBNRTC (Buffalo Niagara) NY'); go('RegionalBikeNetwork_fixed/FeatureServer/6', 'gbnrtc', S, lambda a: rep(S) if 'Fix' in G(a, 'Category') else rack(S))
    S = SV('City of Burlington VT'); go('Bike_Racks/MapServer/0', 'burlingtonvt', S, lambda a: rack(S, f"Bike rack - {G(a, 'RackLocation')}".rstrip(' -'), capacity=cap(a.get('Capacity')), covered='yes' if G(a, 'Covered') == 'Yes' else None) if G(a, 'Status').startswith('Existing') else None)
    S = SV('University of Vermont'); go('UVM_Bicycle_Parking/FeatureServer/0', 'uvm', S, lambda a: rack(S, 'Bike rack (University of Vermont)', capacity=cap(a.get('CAPACITY')), covered='yes' if G(a, 'COVERED') == 'YES' else None) if 'BLDG' not in G(a, 'Layer') and 'SHARE' not in G(a, 'STYLE') else None)
    S = SV('City of Madison WI'); go('OPEN_DATA_TRANS/MapServer/34', 'madisonwi', S, lambda a: rep(S, 'Bike repair station - ' + G(a, 'Description') if G(a, 'Description') else None) if G(a, 'Status') in ('EX', '') and 'Restricted' not in G(a, 'Description') else None)
    S = SV('Village of Arlington Heights IL'); go('AGOL_VAH_Project/MapServer/5', 'arlingtonheightsil', S, lambda a: rack(S, 'Bike rack' + (f" - {G(a, 'NoName')}" if G(a, 'NoName') else ''), capacity=cap(a.get('Approx_Num'))))
    S = SV('City of Fort Collins CO'); go('BikeFacilityPointLocations', 'fortcollinsco', S, lambda a: rep(S) if G(a, 'FACILITYTYPE') == 'Fixit' else rack(S, 'Bike cage') if G(a, 'FACILITYTYPE') == 'Cage' else None)
    S = SV('Pima County AZ (The Loop)'); go('Web_Map_WFL1/FeatureServer/8', 'theloopaz', S, lambda a: rack(S, 'Bike rack - ' + G(a, 'PARKNAME'))); go('Web_Map_WFL1/FeatureServer/9', 'theloopaz', S, lambda a: rep(S, 'Bike repair station - ' + G(a, 'PARKNAME')))
    S = SV('City of Arcadia CA'); go('xsicuXZ553tglig9', 'arcadiaca', S, lambda a: rack(S, f"Bike rack - {G(a, 'Location')}".rstrip(' -')))
    S = SV('Wausau Area MPO WI'); go('MPO_BIKE_MAP_WFL1/FeatureServer/15', 'wausauwi', S, lambda a: rep(S, G(a, 'Name')))
    print('points', len(pts), 'bad', len(bad))
    if 'ADD' in sys.argv: print('added, dup', add_pts.add(pts, 8))
if __name__ == '__main__': points(); lines()
