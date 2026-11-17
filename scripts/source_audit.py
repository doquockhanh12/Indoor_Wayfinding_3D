"""Inventory original read-only GIS; executable independently of Django."""
import hashlib
import json
from pathlib import Path
import sys
from collections import Counter
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shapely.geometry import shape
from shapely.ops import unary_union
from wayfinding.gis.importer import read_gpkg, normalize_floor
from wayfinding.gis.routing import target_access_point, walkable_geometry

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / 'Final Map/UpperFloors_Aligned/VanHanh_8Floors_UpperAligned.gpkg'
FLOORS = ['FB'] + [f'F{i}' for i in range(1,8)]


def audit(source=SOURCE):
    raw = read_gpkg(source)
    report = {'source': str(source), 'source_hash': hashlib.sha256(source.read_bytes()).hexdigest(), 'floors': {}}
    for code in FLOORS:
        selected = [f for f in raw if f['properties']['floor'] == code]
        data = normalize_floor(selected, code)
        walkable = walkable_geometry(data['features'])
        candidates = []
        for f in data['features']:
            p = f['properties']
            if p['source_role'] not in ('entrance','lift_bank','escalator','escape_stair'):
                continue
            try:
                point, status = target_access_point(data['features'],p['id']), 'SOURCE_BOUNDARY_CANDIDATE'
            except ValueError:
                point, status = None, 'BLOCKED_NO_PUBLIC_LANDING'
            candidates.append({'feature_id':p['id'],'name':p['name'],'source_role':p['source_role'],'core_id':p.get('core_id'),'point':point,'status':status,'active':False,'verified':False,'source_evidence':p.get('evidence'),'source_uncertainty':p.get('uncertainty'), 'distance_to_walkable':shape(f['geometry']).distance(walkable)})
        report['floors'][code] = {'count':len(selected),'roles':dict(Counter(f['properties']['source_role'] for f in data['features'])), 'validation':data['validation'],'candidates':candidates,'routes':[{'id':f['properties']['id'],'geometry_type':f['geometry']['type'],'evidence':f['properties'].get('evidence')} for f in data['features'] if f['properties']['role']=='route']}
    return report


if __name__ == '__main__':
    report = audit()
    (ROOT/'data').mkdir(exist_ok=True)
    (ROOT/'data/source_inventory.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    for code, floor in report['floors'].items():
        print(code, floor['count'], floor['validation']['errors'])
        for item in floor['candidates']:
            if item['source_role']=='lift_bank':
                print(item['feature_id'],item['point'],item['distance_to_walkable'],item['status'])
