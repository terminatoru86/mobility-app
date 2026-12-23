"""22 Dec 2026 (night): official map layers behind the ArcGIS links of the replies and of the pages they sent us to. Existing + bikes allowed only."""
import sys, json, re, collections, warnings; warnings.filterwarnings('ignore')
X = sys.argv[1:]; sys.argv = [sys.argv[0], 'x']
from replies_dec22 import dump, rack, add_pts
from replies_dec21 import P, pts, bad
from replies_dec16 import rep
from shapely.geometry import LineString
sys.path.insert(0, '/tmp/crawl'); from cov import *
A = '/tmp/crawl/agd/'
def V(r, k):
    v = r.get(k); v = '' if v is None else re.sub(r'\s+', ' ', str(v)).strip(); return '' if v in ('None', 'nan', '<Null>', 'Null', 'N/A', 'Unnamed', 'Unknown', 'x', '0') else v
T = lambda x: x.title().replace("'S", "'s") if x.isupper() else x
M = lambda rx, s: re.search(rx, s or '', re.I)
SUP, BL, SL = 'Shared-use path', 'Bike lane', 'Shared lane'
def std(t):
    for rx, n in (('buffer', 'Buffered bike lane'), ('protect|separat|cycle track|class iv|curb-level', 'Separated bikeway'), ('sharrow|shared lane|shared road', SL), ('boulevard|neighborhood greenway', 'Bicycle boulevard'), ('shoulder', 'Paved shoulder'), ('mountain|singletrack|single track', 'Mountain bike trail'), ('sidepath', 'Sidepath'), ('shared.?use|multi|path|trail|greenway|class i$|class i\\)', SUP), ('lane|class ii$|class ii\\)', BL), ('route|class iii', 'Bike route')):
        if M(rx, t): return n
    return t or 'Bikeway'
CL = {'1': SUP, '2': BL, '3': 'Bike route', '4': 'Separated bikeway'}
f = lambda n, t: (T(n) or None, t)
def ne(r, n, t, ok): return f(n, t) if ok else None
R = [
 ('mass_dot_bike_inventory', 'MassDOT Bike Inventory', '5ea8a8b71928', lambda r: ne(r, V(r, 'Local_Name') or V(r, 'St_Name'), std(V(r, 'Fac_Type')), V(r, 'Fac_Type') and not M('pedestrian priority', V(r, 'Fac_Type')))),
 ('drcog_bike_co', 'DRCOG Denver region bicycle facility inventory', 'acd214383c42', lambda r: ne(r, V(r, 'name'), std(V(r, 'fac_type')), V(r, 'fac_type') and not V(r, 'pln_yr'))),
 ('central_ohio_morpc', 'MORPC Central Ohio bikeways', 'cde77d6f16d0', lambda r: ne(r, V(r, 'FacilityName') or V(r, 'StreetName'), std(V(r, 'FacilityType')), V(r, 'FacilityStatus') == 'Existing' and not M('Pedestrian|Proposed|Committed|Crossing', V(r, 'FacilityType')))),
 ('ohio_state_us_bike_routes', 'Ohio DOT State and US Bike Routes', '6adfb434a844', lambda r: ne(r, V(r, 'NAME') or V(r, 'NAME2') or 'Ohio state bike route', 'US Bike Route' if V(r, 'BIKE_ROUTE_TYPE') == 'USBR' else 'State bike route', V(r, 'ROUTE_STATUS') in ('Active', 'Designated'))),
 ('pennsylvania_bike_routes', 'PennDOT BicyclePA routes', 'ba69ff02ec96', lambda r: f(V(r, 'TRAIL_NAME') or ('BicyclePA Route ' + V(r, 'BICYCLE_PA_ROUTE') if V(r, 'BICYCLE_PA_ROUTE') else 'US Bike Route ' + V(r, 'US_BIKE_ROUTE')), 'State bike route')),
 ('kane_kendall_il', 'KKCOM Kane and Kendall County bike map', '2ce3c673bc55', lambda r: ne(r, V(r, 'FACNAME') or V(r, 'STNAME'), std(V(r, 'FACTYPE')), V(r, 'STATUS') == 'Existing' and V(r, 'FACTYPE') and not M('sidewalk|hik|pedes', V(r, 'FACTYPE')))),
 ('cuyahoga_oh', 'Cuyahoga County Planning Commission greenways network (existing facilities)', 'c84e2f0802c2', lambda r: ne(r, V(r, 'FAC_NAME') or V(r, 'RD_NAME'), std(V(r, 'FAC_TYPE')), V(r, 'FAC_STATUS') == 'Existing' and V(r, 'FAC_TYPE') and V(r, 'FAC_TYPE') != 'Non-Bikeway')),
 ('king_county_wa_regional', 'King County WA regional trails', 'a053516c1adc', lambda r: ne(r, V(r, 'Trail_Name'), 'Regional trail (shared use)', M('Regional', V(r, 'Trail_Type')) and M('Paved|On Street', V(r, 'Surf_Type')))),
 ('nps_bike_trails', 'National Park Service public trails (bicycle use)', '79ea02f88966', lambda r: ne(r, V(r, 'TRLNAME') or 'Park trail', 'Trail open to bicycles', M('Bicycle', V(r, 'TRLUSE')) and not M('Motor|All-Terrain|ATV|Vehicle', V(r, 'TRLUSE')) and V(r, 'TRLSTATUS') == 'Existing' and V(r, 'TRLFEATTYPE') == 'Park Trail')),
 ('dakota_county_mn', 'Dakota County MN trails', '4b2ad3c4c0f4', lambda r: ne(r, V(r, 'TRAILNAME') or V(r, 'TRLSYSNAME') or V(r, 'CITY_MUNI') + ' trail', BL if M('Lane', V(r, 'SUMMER_USE')) else SUP, V(r, 'SUMMER_USE') != 'Sidewalk' and V(r, 'TRLSTATUS') == 'Open')),
 ('broward_fl', 'Broward MPO bicycle network', '3888303f9dfd', lambda r: ne(r, V(r, 'ST_NAME'), std(V(r, 'type')), M('Marked|Buffered|Paved Shoulder|Shared', V(r, 'type')))),
 ('texas_state_parks_bike', 'Texas Parks and Wildlife state park trails open to bikes', '34e58949ce83', lambda r: ne(r, V(r, 'Name1') or V(r, 'ParkName'), 'Trail open to bicycles', M('Biking', V(r, 'TrailUse')) and not M('sidewalk|proposed|closed', V(r, 'Name1')))),
 ('san_luis_obispo_co_ca', 'SLOCOG existing bikeways 2021', '871c22e4a7ca', lambda r: ne(r, V(r, 'BikewayNam'), SUP if V(r, 'ClassI') == 'Existing' else BL if V(r, 'ClassII') == 'Existing' else 'Bike route', 'Existing' in (V(r, 'ClassI'), V(r, 'ClassII'), V(r, 'ClassIII')))),
 ('wekiva_seminole_fl', 'Seminole County FL existing trails', 'f25d1beafa54', lambda r: ne(r, V(r, 'NAME') or V(r, 'NAME1') or 'Trail', 'Trail open to bicycles', V(r, 'BIKING') == 'Y' or V(r, 'TYPE') == 'BIKING')),
 ('palm_beach_tpa_fl', 'Palm Beach TPA bicycle facilities', 'd3689daee6c3', lambda r: ne(r, V(r, 'name') or V(r, 'road_name') or V(r, 'roadway'), BL if V(r, 'facility_existing') == 'Designated' else std(V(r, 'facility_existing')), V(r, 'facility_existing') not in ('', 'No Facility'))),
 ('madison_wi_paths', 'City of Madison WI bike paths', '4f454863fcc6', lambda r: ne(r, V(r, 'Pri_Name') or 'Madison path', SUP, V(r, 'Status') == 'Existing' and M('Shared|Bike Path|Contraflow', V(r, 'Off_Type')))),
 ('madison_wi_lanes', 'Madison Area MPO bike lanes', '6298bbb87d00', lambda r: f(V(r, 'fullStreetName'), std(V(r, 'On_Type')))),
 ('duluth_mn', 'Duluth-Superior MIC bikeways', 'ce023faabd90', lambda r: ne(r, V(r, 'NAME'), std(V(r, 'Bike_Facilities')), M('Signed|Path|^Bikelane', V(r, 'Bike_Facilities')) and not M('Future|Study', V(r, 'Bike_Facilities') + V(r, 'TYPE')))),
 ('cleveland_oh', 'City of Cleveland existing bike facilities', '5a13edcce941', lambda r: f(V(r, 'Name'), std(V(r, 'Bike')))),
 ('central_iowa_trails_2026', 'Des Moines Area MPO Central Iowa trails 2026', '53710f33538d', lambda r: ne(r, V(r, 'Name') or V(r, 'RegionalName') or V(r, 'Location') + ' trail', std(V(r, 'FacilityDescription')), M('Paved|Lane|Route|Shared|Bou|Protect|Separat|Buffer', V(r, 'FacilityDescription')) and not M('Nature', V(r, 'FacilitySubtype')) and not M('Mowed|water', V(r, 'SurfaceType')))),
 ('orange_county_ca_parks', 'OC Parks trails open to bikes', '8732d8426511', lambda r: ne(r, V(r, 'TrailName'), SUP if V(r, 'RoadBike') == 'Yes' else 'Mountain bike trail', V(r, 'Status') == 'Open' and 'Yes' in (V(r, 'RoadBike'), V(r, 'MtnBike')))),
 ('orange_county_ca_bikeways', 'Orange County CA bikeways 2024', '1f1ce6bf6a64', lambda r: ne(r, V(r, 'Street') if V(r, 'Street') != 'PATH' else V(r, 'City').title() + ' path', std(V(r, 'Sub_Class_Type')), V(r, 'Sub_Class_Type'))),
 ('st_george_ut_trails', 'City of St. George UT trails', '8c34746f92cb', lambda r: ne(r, V(r, 'FacilityName'), std(V(r, 'FacilityType')), M('^EXIS', V(r, 'STATUS')) and M('Multi-use|Bike', V(r, 'FacilityType')))),
 ('napa_county_ca', 'Napa County existing bicycle facilities', '84ac99878c7d', lambda r: ne(r, V(r, 'facility_name') or V(r, 'fac_name') or V(r, 'name') or V(r, 'street') or V(r, 'road_name'), std(re.sub(r'.*\((.*)\).*', r'\1', V(r, 'fac_type')) if 'Buff' not in V(r, 'fac_type') else 'buffer'), V(r, 'fac_type') and not M('Unclass', V(r, 'fac_type')))),
 ('napa_county_trails_ca', 'Napa County trails', '3805779a667d', lambda r: ne(r, V(r, 'TrailName') or V(r, 'TrailSystem'), 'Trail open to bicycles', M('Bike|Bicycle|Multi', V(r, 'TrailUseType')) and not M('planned|proposed', str(r)))),
 ('bay_circuit_ma', 'Bay Circuit Trail (bike route layer)', 'db74bc11ef04', lambda r: ne(r, V(r, 'TRAIL_NAME') or 'Bay Circuit Trail', 'Trail open to bicycles', V(r, 'Mtn_Bike') == 'allowed' and V(r, 'Cycle') != 'not allowed' and V(r, 'BikeRoute2') in ('Off Road', 'Rail Trail'))),
 ('jackson_county_or', 'Jackson County OR bike routes', '2c4fb4a8a309', lambda r: ne(r, V(r, 'STREETNAME'), std(V(r, 'LANE_TYPE')), V(r, 'STAGE') == 'Complete' and V(r, 'LANE_TYPE') != 'On-Street' and not M('Interstate', V(r, 'STREETNAME')))),
 ('bellevue_wa_trails', 'City of Bellevue WA trails', '6ac3fb27e389', lambda r: ne(r, V(r, 'TRAIL_NAME') or 'Bellevue trail', SUP, 'B' in V(r, 'P_B_CLASS') and M('^complete', V(r, 'STATUS')))),
 ('island_county_wa', 'Island County WA trails', '765c48fafbe8', lambda r: ne(r, V(r, 'TRAIL_NAME') or 'Island County trail', 'Trail open to bicycles', V(r, 'BICYCLE') == 'Yes' and V(r, 'TR_STATUS') in ('Existing', ''))),
 ('draper_ut', 'Draper City UT trails', '2497def28d14', lambda r: ne(r, V(r, 'Name'), SUP if M('Paved', V(r, 'Classification')) else 'Mountain bike trail' if M('Bikes Only|Single', V(r, 'Classification')) else 'Multi-use trail', V(r, 'Bikes_Allowed') == 'Yes' and V(r, 'Street_Vehicles_Allowed') == 'No' and not M('Concept', V(r, 'Data_Source')) and V(r, 'Owner') != 'Private')),
 ('sugar_land_tx', 'City of Sugar Land TX existing bikeways', '77bbe2f7d4cd', lambda r: ne(r, V(r, 'Name'), std(V(r, 'Fac_Ty')), V(r, 'Status') in ('EXISTING', 'COMPLETE'))),
 ('redmond_wa_trails', 'City of Redmond WA trails and bicycle facilities', '56afb2678447', lambda r: ne(r, V(r, 'd_TrailName') or 'Redmond trail', SUP if V(r, 'd_SurfaceType') == 'Paved' else 'Multi-use trail', V(r, 'd_TrailStatus') == 'Existing Developed' and V(r, 'd_Bicycle') == 'Yes' and V(r, 'd_SurfaceType') in ('Paved', 'Soft'))),
 ('redmond_wa_trails', None, '0e54b259a304', lambda r: ne(r, V(r, 'd_StreetName') or V(r, 'StreetName') or V(r, 'Street'), std(V(r, 'd_Existing_R') if not M('^No', V(r, 'd_Existing_R')) else V(r, 'd_Existing_L')), M('Lane|Sharrow|Track|Shoulder|Path', V(r, 'd_Existing_R')) or M('Lane|Sharrow|Track|Shoulder|Path', V(r, 'd_Existing_L')))),
 ('englewood_co_routes', 'City of Englewood CO bike routes', 'df8be068d553', lambda r: ne(r, V(r, 'NAME') or V(r, 'Street_nam'), 'Bike route', V(r, 'STATUS') == 'Existing' and V(r, 'Gov_unit') in ('Englewood', 'Sheridan'))),
 ('volusia_fl_unpaved', 'Volusia County FL existing unpaved trails', '0224057f36bd', lambda r: ne(r, V(r, 'TrailName') or V(r, 'Name'), 'Trail open to bicycles', V(r, 'Type') == 'M BIKING' or V(r, 'SubType') in ('BHE', 'BH'))),
 ('cedar_rapids_ia_trails', 'City of Cedar Rapids IA open trails', 'cb22a0a8a7c4', lambda r: ne(r, V(r, 'Trail_Name'), std(V(r, 'Trail_Type')), V(r, 'Trail_Type') and not M('Walking', V(r, 'Trail_Type')))),
 ('centre_region_pa', 'Centre Region PA bike routes', '2feee0eee7cc', lambda r: f(V(r, 'Name') or V(r, 'PathNumber'), std(V(r, 'FacilityType')))),
 ('champaign_urbana_il', 'Bike at Illinois / Champaign-Urbana trails and bikeways', '032985aa483d', lambda r: ne(r, V(r, 'Name'), SUP if M('Off-Street', V(r, 'PathCatego')) else 'On-street bikeway', M('Off-Street Trail|On-Street', V(r, 'PathCatego')))),
 ('champaign_urbana_il', None, '8f0eb416bb15', lambda r: ne(r, V(r, 'Name') or 'University of Illinois campus bikeway', std(V(r, 'TYPE')), V(r, 'TYPE'))),
 ('vernon_hills_il', 'Village of Vernon Hills IL bike paths', '70a981fa47a0', lambda r: ne(r, V(r, 'NAME'), std(V(r, 'BIKEWAYTYPE')), V(r, 'LIFECYCLESTATUS') == 'Active' and V(r, 'BIKEWAYTYPE'))),
 ('mchenry_county_il', 'McHenry County IL local bike trails', '9705dceea1ec', lambda r: ne(r, V(r, 'FACNAME') or V(r, 'STNAME'), 'Bike trail', V(r, 'FACTYPE') == 'Bike Trail' and V(r, 'STATUSNEW') == 'Existing' and not M('closed', V(r, 'SYSDES')))),
 ('arlington_tx', 'City of Arlington TX hike and bike', 'ab8812b02777', lambda r: ne(r, V(r, 'StreetName'), std(V(r, 'FacilityType')), V(r, 'Status') == 'Existing')),
 ('arlington_tx', None, 'cca4e5749cb3', lambda r: ne(r, V(r, 'TrailName') or V(r, 'StreetName') or V(r, 'Name') or 'Arlington trail', SUP, V(r, 'Status') == 'Existing')),
 ('san_marcos_tx', 'City of San Marcos TX bicycle routes', '1c7da00eed4d', lambda r: ne(r, V(r, 'Location'), std(V(r, 'Facility')) if V(r, 'Facility') else 'Paved shoulder', V(r, 'Facility') not in ('', 'Conflict Zone') or V(r, 'Type') == 'Wide Shoulder')),
 ('paso_robles_ca', 'City of Paso Robles CA bikeways', '9898488ea1e8', lambda r: ne(r, V(r, 'NAME') or V(r, 'STREET') or V(r, 'LOCATION') or 'Paso Robles bikeway', CL.get(V(r, 'CLASS')[:1], 'Bikeway'), V(r, 'PROP_EXIST') == 'E')),
 ('torrance_ca', 'City of Torrance CA bike facilities', 'ba627f806748', lambda r: ne(r, V(r, 'SEGMENT'), BL if V(r, 'CLASS')[:1] == '2' else 'Bike route', M('Existing', V(r, 'NOTE')))),
 ('newton_ks', 'City of Newton KS pathways', '6a436cd8b125', lambda r: ne(r, V(r, 'Name') or 'Newton bike path', 'Bike path', V(r, 'Type') == 'Bike Path')),
 ('wausau_wi', 'Wausau MPO bike map', 'c73f4cfa6fd8', lambda r: ne(r, V(r, 'Name') or 'Wausau bikeway', 'Bike route' if V(r, 'Signed_Bike_Route') == 'Yes' else 'Bikeway', V(r, 'Status') == 'Current')),
 ('canon_city_co', 'Canon City CO trails', '02040b862c80', lambda r: ne(r, V(r, 'Trail_Name') or V(r, 'Ts_PrimaryName'), 'Trail open to bicycles', V(r, 'Ts_AllowBikes') == '1' and V(r, 'ATV_USE') != 'Yes' and V(r, 'Status') in ('Open', 'Established Trail'))),
 ('minneapolis_mn_2026', 'City of Minneapolis bikeways 2026', 'baeaf54a2350', lambda r: f(V(r, 'NAME'), std(V(r, 'TYPE')))),
 ('westminster_co', 'City of Westminster CO trails', 'ed1a6a7ce5ed', lambda r: ne(r, V(r, 'TrailName'), SUP, V(r, 'Bike') == 'Yes' and V(r, 'Designation') in ('Designated', 'Street Connector', 'Park'))),
 ('westchester_ny', 'Westchester County NY trailway system', '33444e383753', lambda r: ne(r, V(r, 'NAME') or V(r, 'NAME_2'), SUP if V(r, 'STATUS') == 'PATHEXST' else 'Bike route', V(r, 'STATUS') in ('PATHEXST', 'ROUTEXST', 'SLDREXST') and M('mixed|biking', V(r, 'USES')) and V(r, 'TYPE') != 'sidewalk')),
 ('wilmington_nc', 'Wilmington Urban Area MPO trails', 'a66916a282c6', lambda r: ne(r, V(r, 'Trail'), 'Trail open to bicycles', M('Bicycle', V(r, 'Type')))),
 ('douglas_county_wa', 'Douglas County WA trails', '682a33c14d05', lambda r: ne(r, V(r, 'TrailName'), SUP, M('Apple Capital|Rocky Reach', V(r, 'TrailName')))),
 ('fridley_mn', 'City of Fridley MN trails', '0d97c069511c', lambda r: ne(r, V(r, 'name') or 'Fridley trail', std(V(r, 'class')), V(r, 'status') == 'CURRENT' and M('Trail|Bike|Path', V(r, 'class')))),
 ('washington_city_ut', 'Washington City UT trails', '9cf906aee916', lambda r: ne(r, V(r, 'NAME'), SUP, 'Yes' in (V(r, 'ROADCYCLE'), V(r, 'MTBCYCLE')))),
 ('gardner_ks', 'City of Gardner KS trails', '3a2eaa1dff9c', lambda r: ne(r, V(r, 'TrailName'), SUP, V(r, 'DISPLAY') == 'Shared Use Path' and V(r, 'Status') == 'Open')),
 ('erie_co_trails', 'Town of Erie CO trails', '1e064195cabb', lambda r: ne(r, V(r, 'NAME') or 'Erie trail', BL if M('LANE', V(r, 'TRAIL_TYPE_ER')) else SUP, V(r, 'TRAIL_TYPE_ER') in ('LOCAL TRAIL', 'SPINE TRAIL', 'BIKE LANE', 'SINGLETRACK') and V(r, 'OWNEDBY') not in ('Private', 'HOA'))),
 ('clark_county_nv', 'City of Henderson NV open data trails', 'eab440766f34', lambda r: ne(r, V(r, 'NAME'), SUP, V(r, 'STATUS') == 'EXISTING' and V(r, 'TYPE') == 'PAVED')),
 ('carver_scott_mn', 'Carver and Scott County MN open data trails', 'a81eca1094f3', lambda r: ne(r, V(r, 'TrailName') or V(r, 'SystemName') or V(r, 'CityMuni') + ' trail', SUP, V(r, 'Status') == 'Open' and V(r, 'TrailType') == 'Trail' and V(r, 'OwnerType') != 'Private' and (V(r, 'RoadBike') == 'Yes' or V(r, 'DesignUse') == 'Shared Use' or V(r, 'BikeFacilityType')))),
 ('charlotte_county_fl', 'Charlotte County FL bike trails', '37394bdcc385', lambda r: ne(r, V(r, 'NAME') or 'Bike Trail', SUP, V(r, 'TYPE') == 'BIKE' and V(r, 'COMPLETE') != 'NO')),
 ('assateague_nps', 'Assateague Island NPS bike path', 'ae2cbe270bc8', lambda r: f('Assateague Island bike path', SUP)),
 ('andover_ma_bike', 'Town of Andover MA bike routes', 'f5f55dabd23a', lambda r: f(V(r, 'FULLNAME'), 'Bike route')),
 ('san_juan_capistrano_ca', 'City of San Juan Capistrano CA trails and bikeways', '8ba239bdcfc8', lambda r: ne(r, V(r, 'NAME'), 'Trail open to bicycles', V(r, 'STATUS') == 'Active' and M('Bike', V(r, 'MODE')) and V(r, 'OWNER') != 'Private')),
 ('san_juan_capistrano_ca', None, '6556b0023097', lambda r: ne(r, V(r, 'NAME'), CL.get(V(r, 'TYPE')[-1:], 'Bikeway'), V(r, 'STATUS') == 'Active' and V(r, 'TYPE'))),
 ('lake_stevens_wa', 'City of Lake Stevens WA bicycle infrastructure', 'b479b3b3a11b', lambda r: ne(r, V(r, 'Road'), {'Class 1': SUP, 'Class 2': BL, 'Class 3': 'Bike route'}.get(V(r, 'Class')[:7], 'Paved shoulder'), V(r, 'Constructed') == '1' and M('Class|Shoulder', V(r, 'Class')))),
 ('lansing_mi', 'City of Lansing MI bicycle facilities', '6c6e28f28e5e', lambda r: ne(r, V(r, 'FULLNAME') or 'Lansing path', std(V(r, 'NMF').replace('Paved Shoulder/', '')), V(r, 'NMF') in ('Paved Shoulder/Bike Lane', 'Shared Use Path', 'Existing Bike Route'))),
 ('minnesota_mrt', 'Mississippi River Trail bikeway, Minnesota DOT', '3f7b08f87b9e', lambda r: f('Mississippi River Trail (US Bike Route 45)', 'US Bike Route')),
 ('flint_genesee_mi', 'Flint and Genesee County MI trail map', '25760d0bd5a1', lambda r: ne(r, V(r, 'NAMELOCAL') or V(r, 'LegTrail'), std(V(r, 'TRAILTYP')), V(r, 'STATUS') == 'Existing' and M('Multi|Bike', V(r, 'TRAILTYP')))),
 ('los_gatos_ca_trails', 'Town of Los Gatos CA park trails', 'd958a8a9c45e', lambda r: ne(r, V(r, 'TrailName') or V(r, 'ParkName') + ' trail', 'Trail open to bicycles', M('Biking', V(r, 'TrailUseType')) and V(r, 'MaintainedBy') != 'Private')),
 ('marysville_oh', 'City of Marysville OH bike paths', '11b5f4c594fb', lambda r: ne(r, V(r, 'name') or 'Marysville bike path', 'Bike path', V(r, 'type') == 'Bike Path')),
 ('buffalo_ny_region', 'GBNRTC Regional Bike Network, Buffalo NY', '85de7678437e', lambda r: ne(r, V(r, 'Road_Name') or V(r, 'Name'), std(V(r, 'Facility').replace('On Road - ', '')), not M('Design|Alternate|proposed', V(r, 'Name') + V(r, 'Notes')))),
 ('buffalo_ny_region', None, '7d1cdfb3d329', lambda r: f(V(r, 'Name') or V(r, 'NAME') or V(r, 'TRAIL_NAME') or 'Greenway trail', SUP)),
 ('madison_mpo_mtb_2', 'Madison Area MPO mountain bike trails', '7d314c8bbef0', lambda r: f(V(r, 'Pri_Name') or V(r, 'Name') or 'Mountain bike trail', 'Mountain bike trail')),
 ('metc_mn', 'Metropolitan Council regional trails and bikeways, Twin Cities', '732f5b7ad4d1', lambda r: ne(r, V(r, 'TRAILNAME') if V(r, 'TRAILNAME') != 'Not Named' else V(r, 'PARL_RD') or V(r, 'CITY_MUNI') + ' trail', std(V(r, 'SUMMER_USE')) if V(r, 'SUMMER_USE') != 'Multi-Use Trail' else SUP, V(r, 'TRLSTATUS') == 'Open' and M('Multi-Use Trail|Shared Lane|Bike|Cycle', V(r, 'SUMMER_USE')) and V(r, 'OWNERTYPE') != 'Private' and V(r, 'PRVTE_SYS') != 'Yes' and V(r, 'SURFACETYP') not in ('Snow', 'Water', 'Chunk Wood')))]
if 'ATT' in X:
    for k, s, h, fn in R:
        d = json.load(open(A + h + '.json')); n = collections.Counter(); e = 0
        for x in d['f']:
            v = fn(x['attributes'])
            if v: n[v[1]] += 1; e += not v[0]
        print(k, len(d['f']), sum(n.values()), 'fara nume', e, dict(n.most_common(8)), ([a for a in d['f'][0]['attributes']][:14] if e > sum(n.values()) * .4 else ''))
    sys.exit()
DEF = {'drcog_bike_co': 'Denver region bikeway', 'central_ohio_morpc': 'Central Ohio bikeway', 'palm_beach_tpa_fl': 'Palm Beach County bikeway', 'napa_county_ca': 'Napa County bikeway', 'redmond_wa_trails': 'Redmond bikeway', 'minneapolis_mn_2026': 'Minneapolis bikeway', 'san_luis_obispo_co_ca': 'San Luis Obispo County bikeway', 'kane_kendall_il': 'Kane-Kendall bikeway', 'orange_county_ca_parks': 'OC Parks trail', 'metc_mn': 'Twin Cities bikeway'}
R = [(k + '_gis', *z) for k, *z in R]; DEF = {k + '_gis': v for k, v in DEF.items()}
own = {k for k, *_ in R}; I = build(own); NEW = []
def inew(k):
    r = np.zeros(len(k), bool)
    for a in NEW: p = np.searchsorted(a, k); p[p == len(a)] = 0; r |= a[p] == k
    return r
def cover(a):
    h = np.zeros(len(a), bool)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            k = KEY(a[:, 0] + i * S, a[:, 1] + j * S); p = np.searchsorted(I, k); p[p == len(I)] = 0; h |= I[p] == k
            if NEW: h |= inew(k)
    return h
OUT = collections.OrderedDict(); buf = []; tot = 0
for k, s, h, fn in R:
    o = OUT.setdefault(k, [None, []]); o[0] = o[0] or s + ' (linked in the records replies), Dec 2026'
    d = json.load(open(A + h + '.json')); a = b = 0; buf = []
    for x in d['f']:
        v = fn(x['attributes']); 
        if not v: continue
        for p in (x.get('geometry') or {}).get('paths') or []:
            c = [(q[0], q[1]) for q in p if isinstance(q[0], (int, float))]
            if len(c) < 2: continue
            q = [z for w in c for z in (w[1], w[0])]; L = km(q); a += L
            if L < .015: continue
            sm = sam(q); hh = cover(sm); fr = hh.mean()
            if fr >= .7: continue
            if fr > .2 and L > .6:   # keep only the parts the app does not have
                runs = []; i = 0
                while i < len(sm):
                    if hh[i]: i += 1; continue
                    j = i
                    while j < len(sm) and (not hh[j] or (j + 3 < len(sm) and not hh[j:j + 4].all())): j += 1
                    if j - i > 10: runs.append(sm[max(0, i - 1):j + 1])
                    i = j
                ps = [list(map(tuple, r[:, ::-1])) for r in runs]
            else: ps = [c]
            for c2 in ps:
                l = LineString(c2).simplify(.00002); q2 = [z for w in l.coords for z in (w[1], w[0])]; b += km(q2)
                o[1].append((v[0] or DEF.get(k) or v[1], v[1], l)); buf.append(KEY(*sam(q2).T))
    if buf: NEW.append(np.unique(np.concatenate(buf)))
    if len(NEW) > 6: NEW = [np.unique(np.concatenate(NEW))]
    tot += b; print(k, 'in layer', round(a, 1), 'new', round(b, 1), flush=True)
print('TOTAL new km', round(tot))
if 'LINES' in X:
    for k, (s, L) in OUT.items():
        if L: dump(k + '.json', k.replace('_', ''), L, s)
