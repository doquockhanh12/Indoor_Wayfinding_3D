"""Offline extraction of exactly the eight supplied GPKG layers; no source edits."""
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shapely.geometry import shape, Polygon, mapping
from wayfinding.gis.importer import read_gpkg, import_floor
from wayfinding.gis.routing import connector_links, target_access_point
from scripts.source_audit import ROOT, SOURCE, FLOORS, audit


def prepare(source=SOURCE):
    before = hashlib.sha256(source.read_bytes()).hexdigest()
    raw = read_gpkg(source)
    destination = ROOT/'data/demo'
    destination.mkdir(parents=True, exist_ok=True)
    floors, records = {}, []
    for code in FLOORS:
        features = [f for f in raw if f['properties']['floor'] == code]
        output = destination/f'floor_map_{code}.geojson'
        output.write_text(json.dumps({'type':'FeatureCollection','crs':{'type':'name','properties':{'name':'LOCAL:VHM relative image grid'}},'features':features},ensure_ascii=False),encoding='utf-8')
        floors[code] = import_floor(output)
        assert not floors[code]['validation']['errors'], floors[code]['validation']['errors']
        by_id = {f['properties']['id']:f for f in floors[code]['features']}
        for feature in features:
            original, extracted = shape(feature['geometry']), shape(by_id[feature['properties']['id']]['geometry'])
            assert original.equals_exact(extracted,0), (code,feature['properties']['id'])
            assert original.symmetric_difference(extracted).is_empty
        records.append({'floor':code,'filename':output.name,'source_layer':code,'count':len(features),'source_hash':before,'asset_hash':floors[code]['source_hash'],'geometry_symmetric_difference':0})
    # LIFT_A is an explicit source core identity present on all eight supplied layers.
    # Landings are points on its actual shared public circulation boundary, never nearest-core joins.
    links = []
    for first,second in zip(FLOORS,FLOORS[1:]):
        links.append({'connector_id':'LIFT_A','type':'elevator','direction':'both','cost':15,'status':'DEMO_SOURCE_LOGICAL','verified':False,
            'evidence':f'Immutable GPKG {before}; layers {first}/{second}; source role lift_bank and core_id LIFT_A; both endpoints on shared LIFT_A / CIRCULATION boundary. Explicit offline floor order FB,F1,F2,F3,F4,F5,F6,F7. Source aligned-core identity only; service operation/public accessibility/shaft doors not field verified.',
            'from':{'floor':first,'feature_id':'LIFT_A','point':target_access_point(floors[first]['features'],'LIFT_A')},
            'to':{'floor':second,'feature_id':'LIFT_A','point':target_access_point(floors[second]['features'],'LIFT_A')}})
    connector_links(floors,links)
    (destination/'connector_mapping.json').write_text(json.dumps(links,ensure_ascii=False,indent=2),encoding='utf-8')
    manifest = {'source_hash':before,'floors':records,'connector_mapping':'connector_mapping.json','checkpoints_active':0,'field_status':'UNVERIFIED'}
    (destination/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    inventory = audit(source)
    (ROOT/'data/source_inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
    (destination/'checkpoint_candidates.json').write_text(json.dumps({code:inventory['floors'][code]['candidates'] for code in FLOORS},ensure_ascii=False,indent=2),encoding='utf-8')
    assert hashlib.sha256(source.read_bytes()).hexdigest() == before
    write_reports(inventory,links)
    prepare_synthetic()
    return manifest


def prepare_synthetic():
    """Small separate-building and rejected-input fixtures, unrelated to source geometry."""
    root=ROOT/'data/synthetic'
    def fixtures(code):
        hall=Polygon([(0,0),(20,0),(20,20),(0,20)],holes=[[(8,8),(12,8),(12,12),(8,12)]])
        records=[('hall','circulation',hall),('shop','tenant',Polygon([(8,8),(12,8),(12,12),(8,12)])),('lift','lift_bank',Polygon([(20,8),(22,8),(22,12),(20,12)]))]
        return [{'type':'Feature','properties':{'id':fid,'name':fid,'role':role,'floor':code,**({'core_id':'SYNTHETIC_LIFT'} if fid=='lift' else {})},'geometry':mapping(geometry)} for fid,role,geometry in records]
    for count in (2,5,10):
        directory=root/f'building_{count}_floors';directory.mkdir(parents=True,exist_ok=True)
        links=[]
        for i in range(1,count+1):
            code=f'F{i}';filename=f'floor_map_{code}.geojson'
            (directory/filename).write_text(json.dumps({'type':'FeatureCollection','features':fixtures(code)}),encoding='utf-8')
            assert not import_floor(directory/filename)['validation']['errors']
            if i<count:
                links.append({'connector_id':'SYNTHETIC_LIFT','type':'elevator','direction':'both','evidence':'Synthetic fixture explicit identity, unrelated to VHM.','from':{'floor':code,'feature_id':'lift','point':[20,10]},'to':{'floor':f'F{i+1}','feature_id':'lift','point':[20,10]}})
        (directory/'connector_mapping.json').write_text(json.dumps(links,indent=2),encoding='utf-8')
    (root/'sparse_F1_F3.json').write_text(json.dumps({'files':['building_5_floors/floor_map_F1.geojson','building_5_floors/floor_map_F3.geojson'],'expected':{'highest':'F3','count':2,'missing':['F2']}}),encoding='utf-8')
    invalid=root/'invalid';invalid.mkdir(exist_ok=True)
    for kind in ('missing_corridor','overlap','disconnected','floor_conflict'):
        directory=invalid/kind;directory.mkdir(exist_ok=True)
        features=fixtures('F2' if kind=='floor_conflict' else 'F1')
        if kind=='missing_corridor':features=features[1:]
        elif kind=='overlap':
            extra=json.loads(json.dumps(features[1]));extra['properties']['id']='overlap';features.append(extra)
        elif kind=='disconnected':
            extra=json.loads(json.dumps(features[0]));extra['properties']['id']='detached';extra['geometry']=mapping(Polygon([(30,30),(32,30),(32,32),(30,32)]));features.append(extra)
        (directory/'floor_map_F1.geojson').write_text(json.dumps({'type':'FeatureCollection','features':features}),encoding='utf-8')
    (root/'README.md').write_text('Synthetic 2/5/10-floor buildings each use an explicit independent connector mapping. Never combine mapping across building IDs. sparse_F1_F3.json references the filename-gap scenario. invalid/ fixtures must reject import or return blocking validation errors. None are mall source or actual architecture.\n',encoding='utf-8')


def write_reports(inventory,links):
    lines = ['# Source inventory','',f"Source SHA-256: `{inventory['source_hash']}`.",'','Direct read-only GeoPackage extraction. Source coordinates and every ring/hole are preserved exactly. CRS 100000: LOCAL_CS VHM relative image grid, X east/Y north, relative unit. No metre calibration or field verification. Floor order FB,F1–F7 is explicit fixture metadata, not geometry inference.','', 'Normalized role mapping: tenant/event_hall→unit; circulation→corridor; wall/service/well/goods_lift_zone→obstacle; lift_bank/escalator/escape_stair→connector; WC/ATM/information→poi; entrance→access. Source route/connection/approach_route/shared_landing remain auxiliary route features and never extend public circulation. Source-role, evidence, uncertainty and core_id remain in properties.','', 'F1/F4 EGRESS_W shared_landing is separate auxiliary egress context; hidden doorway is not asserted public. F6 CGV internal route lines are retained without routing through the tenant. Escape stairs are candidates, never default public evacuation paths.','']
    for index,(code,floor) in enumerate(inventory['floors'].items()):
        lines.extend([f'## {code} — layer {code}, floorOrder {index-1}', '',f"{floor['count']} features. Source role counts: `{json.dumps(floor['roles'],ensure_ascii=False)}`.",'', '| Feature ID | Source role | Name | Geometry |','|---|---|---|---|'])
        raw = read_gpkg(SOURCE)
        for f in raw:
            p=f['properties']
            if p['floor']==code:
                lines.append(f"| {p['id']} | {p['role']} | {str(p['name']).replace('|','/')} | {f['geometry']['type']} |")
        lines.extend(['','Checkpoint candidates (all inactive, UNVERIFIED): '+', '.join(f"`{c['feature_id']}` ({c['status']})" for c in floor['candidates'])+'.',''])
    (ROOT/'SOURCE_INVENTORY.md').write_text('\n'.join(lines),encoding='utf-8')
    lines=['# Connector matrix','','DEMO source-logical mapping only; real-world status UNVERIFIED. No nearest-floor/core matching. Each endpoint is a shared boundary point of the explicit source LIFT_A core and CIRCULATION. Logical elevator travel is bidirectional for the demo; actual public service, stopping pattern, door and accessible dimensions require survey. FB source uncertainty explicitly says inter-floor identity/registration unresolved; this mapping uses source aligned core identity as a demo assumption, never as field certification.','','| From | To | Connector ID | Type | Direction | Status |','|---|---|---|---|---|---|']
    for link in links:
        lines.append(f"| {link['from']['floor']} {link['from']['point']} | {link['to']['floor']} {link['to']['point']} | LIFT_A | elevator | both (demo logical) | DEMO_SOURCE_LOGICAL / field UNVERIFIED |")
    lines.extend(['','Evidence: exact `core_id=LIFT_A`, `role=lift_bank`, shared public circulation boundary on every layer; explicit endpoints and immutable source hash in `data/demo/connector_mapping.json`. All public multi-floor routes can use this single evidenced core; no claim that all banks are public.','', 'Other elevators B_W/B_E: same IDs retained and public boundary contacts listed in inventory; no travel links activated. Escalators: actual operating direction is absent; BLOCKED for public multi-floor links. Escape stairs: public access/direction unverified; BLOCKED. Source ancillary landing/approach lines do not authorize routing through occupied tenants. A missing mapping or endpoint is a hard route error.'])
    (ROOT/'CONNECTOR_MATRIX.md').write_text('\n'.join(lines),encoding='utf-8')


if __name__=='__main__':
    print(json.dumps(prepare(),ensure_ascii=False,indent=2))
