import json, os, re, urllib.request
TOK = re.search(r"kMapillaryToken = '([^']+)'", open('lib/data/mapillary.dart', encoding='utf-8').read()).group(1)
os.makedirs('old_points', exist_ok=True); R = {}
for k, i in json.load(open('data/old_points.json')).items():
    R[k] = json.loads(urllib.request.urlopen(f'https://graph.mapillary.com/{i}?access_token={TOK}&fields=id,computed_geometry,geometry,computed_compass_angle,compass_angle,camera_parameters,camera_type,width,height,is_pano', timeout=60).read())
json.dump(R, open('old_points/list.json', 'w')); print(len(R))
