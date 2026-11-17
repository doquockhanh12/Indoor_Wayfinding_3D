import copy
import json
import math
from pathlib import Path
import tempfile
import unittest
from shapely.geometry import Polygon, Point, mapping, shape, LineString

from wayfinding.gis import import_floor, parse_floor_filename, floor_summary, build_graph, route_floor, route_building, connector_links, validate_point, target_access_point, shortest_path, read_gpkg, route_steps, access_point_info
from wayfinding.gis.importer import normalize_floor
from wayfinding.gis.routing import walkable_geometry

ROOT = Path(__file__).resolve().parents[1]


def feature(fid, role, polygon, floor='F1', **extra):
    return {'type':'Feature','properties':{'id':fid,'role':role,'floor':floor,'name':fid,**extra},'geometry':mapping(polygon)}


def synthetic(floor='F1'):
    return normalize_floor([
        feature('hall','circulation',Polygon([(0,0),(20,0),(20,20),(0,20)],holes=[[(8,8),(12,8),(12,12),(8,12)]]),floor),
        feature('shop','tenant',Polygon([(8,8),(12,8),(12,12),(8,12)]),floor),
        feature('lift','lift_bank',Polygon([(20,8),(22,8),(22,12),(20,12)]),floor,core_id='LIFT_A'),
    ],floor)


class GISUnitTests(unittest.TestCase):
    def test_filename_and_dynamic_floor_count(self):
        for count in (2,5,10):
            codes=[parse_floor_filename(f'floor_map_F{i}.geojson') for i in range(1,count+1)]
            self.assertEqual(floor_summary(codes)['count'],count)
        self.assertEqual(floor_summary(['F1','F3'])['missing'],['F2'])
        for value in ['../floor_map_F1.gpkg','floor_map_F01.gpkg','floor_map_B0.geojson','floor_map_f1.gpkg','floor_map_F1.zip','floor_map_F1.GPKG']:
            with self.assertRaises(ValueError): parse_floor_filename(value)

    def test_walkable_holes_and_no_fake_shortcuts(self):
        data=synthetic(); features=data['features']
        self.assertFalse(data['validation']['errors'])
        self.assertFalse(validate_point(features,[10,10]))
        self.assertFalse(validate_point(features,[21,10]))
        self.assertFalse(validate_point(features,[float('nan'),0]))
        self.assertTrue(validate_point(features,[3,3]))
        points=route_floor(features,[2,10],[18,10])
        self.assertGreater(len(points),2)
        for a,b in zip(points,points[1:]): self.assertTrue(walkable_geometry(features).covers(LineString([a,b])))
        self.assertEqual(route_floor(features,[2,2],[18,2]),[[2,2],[18,2]])

    def test_astar_matches_dijkstra_graph_cost(self):
        graph=build_graph(synthetic()['features'])
        for a,b in [(0,len(graph['nodes'])-1),(2,8),(3,11)]:
            self.assertAlmostEqual(shortest_path(graph,a,b)[1],shortest_path(graph,a,b,dijkstra=True)[1])

    def test_validation_missing_overlap_disconnected(self):
        raw=synthetic()['features']; raw[0]['properties']['role']='poi'
        self.assertTrue(normalize_floor(raw,'F1')['validation']['errors'])
        raw=synthetic()['features']
        raw.append(feature('overlap','tenant',Polygon([(9,9),(11,9),(11,11),(9,11)])))
        self.assertTrue(any('overlap' in e for e in normalize_floor(raw,'F1')['validation']['errors']))

    def test_security_schema_limits_and_source_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'floor_map_F1.geojson'
            for payload in [[],{'type':'FeatureCollection','features':[]}, {'type':'FeatureCollection','features':[feature('a','circulation',Polygon([(0,0),(3,0),(3,3),(0,0)]),'F2')]}]:
                p.write_text(json.dumps(payload),encoding='utf-8')
                with self.assertRaises(ValueError):import_floor(p)
            payload={'type':'FeatureCollection','features':[feature('a','circulation',Polygon([(0,0),(3,0),(3,3),(0,0)]),name='<script>alert(1)</script>')]}
            p.write_text(json.dumps(payload),encoding='utf-8')
            with self.assertRaises(ValueError):import_floor(p)
            p.write_text('{"a":NaN}',encoding='utf-8')
            with self.assertRaises(ValueError):import_floor(p)

    def test_dynamic_multibuilding_connectors(self):
        for count in (2,5,10):
            floors={f'F{i}':synthetic(f'F{i}') for i in range(1,count+1)}
            links=[{'connector_id':'LIFT_A','type':'elevator','direction':'both','evidence':'synthetic explicit identity','from':{'floor':f'F{i}','feature_id':'lift','point':[20,10]},'to':{'floor':f'F{i+1}','feature_id':'lift','point':[20,10]}} for i in range(1,count)]
            result=route_building(floors,'F1',[2,2],f'F{count}',[2,2],links,cart=True)
            self.assertEqual(sum('connector' in s for s in result['segments']),count-1)
            with self.assertRaises(ValueError):route_building(floors,'F1',[2,2],f'F{count}',[2,2],[],cart=True)
            broken=copy.deepcopy(links);broken[0]['from']['point']=[19,10]
            with self.assertRaises(ValueError):connector_links(floors,broken)
            with self.assertRaises(ValueError):connector_links({'F1':floors['F1']},links)

    def test_escalator_direction_stair_cart_and_building_boundary(self):
        for kind in ('escalator','stairs'):
            floors={f'F{i}':synthetic(f'F{i}') for i in (1,2)}
            for data in floors.values():
                data['features'][-1]['properties']['connector_type']=kind
            link={'connector_id':'LIFT_A','type':kind,'direction':'from_to','evidence':'explicit synthetic direction','from':{'floor':'F1','feature_id':'lift','point':[20,10]},'to':{'floor':'F2','feature_id':'lift','point':[20,10]}}
            self.assertTrue(route_building(floors,'F1',[2,2],'F2',[2,2],[link])['segments'])
            with self.assertRaises(ValueError):route_building(floors,'F2',[2,2],'F1',[2,2],[link])
            with self.assertRaises(ValueError):route_building(floors,'F1',[2,2],'F2',[2,2],[link],cart=True)
            floors['F1']['building_id']=1;floors['F2']['building_id']=2
            with self.assertRaises(ValueError):connector_links(floors,[link])
            floors['F2']['building_id']=1
            broken=copy.deepcopy(link);broken['to']['feature_id']='missing'
            with self.assertRaises(ValueError):connector_links(floors,[broken])

    def test_source_access_wins_and_is_explicitly_unverified(self):
        data=synthetic()
        data['features'].append(feature('real-door','access',Point(8,10),target_id='shop'))
        access=access_point_info(data['features'],'shop')
        self.assertEqual(access['point'],[8,10]);self.assertEqual(access['source_access_id'],'real-door')
        self.assertFalse(access['verified'])

    def test_instructions_turns_landmarks_and_floor_confirmation(self):
        floors={'F1':synthetic(),'F2':synthetic('F2')}
        steps=route_steps([{'floor':'F1','points':[[2,2],[6,2],[6,6],[7,6],[7,7]]}],floors)
        turns=[step for step in steps if step['type']=='turn']
        self.assertEqual([step['turn'] for step in turns],['left','right','left'])
        self.assertTrue(all(step['landmark_id'] is None for step in turns))
        straight=route_steps([{'floor':'F1','points':[[2,2],[3,2],[4,2],[6,2]]}],floors)
        self.assertEqual([step['type'] for step in straight],['start','destination'])
        self.assertAlmostEqual(straight[-1]['distance'],4)
        self.assertEqual(straight[-1]['remaining_distance'],0)
        link={'connector_id':'LIFT_A','type':'elevator','direction':'both','cost':15,'evidence':'synthetic','from':{'floor':'F1','feature_id':'lift','point':[20,10]},'to':{'floor':'F2','feature_id':'lift','point':[20,10]}}
        route=route_building(floors,'F1',[2,2],'F2',[2,2],[link])
        self.assertAlmostEqual(route['graph_cost']-route['distance'],15)
        steps=route_steps(route['segments'],floors)
        transition=next(i for i,step in enumerate(steps) if step['type']=='connector')
        self.assertEqual(steps[transition]['floor'],'F1')
        self.assertEqual(steps[transition+1]['type'],'floor_arrival')
        self.assertEqual(steps[transition+1]['floor'],'F2')


class GISSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.floors={p.stem.removeprefix('floor_map_'):import_floor(p) for p in (ROOT/'data/demo').glob('floor_map_*.geojson')}
        cls.links=json.loads((ROOT/'data/demo/connector_mapping.json').read_text('utf-8'))

    def test_all_eight_geometry_preserved(self):
        original=read_gpkg(ROOT.parent/'Final Map/UpperFloors_Aligned/VanHanh_8Floors_UpperAligned.gpkg')
        self.assertEqual(len(self.floors),8)
        self.assertEqual(sum(len(d['features']) for d in self.floors.values()),383)
        for feature in original:
            p=feature['properties'];data=self.floors[p['floor']]
            self.assertFalse(data['validation']['errors'])
            target=next(f for f in data['features'] if f['properties']['id']==p['id'])
            self.assertTrue(shape(feature['geometry']).equals_exact(shape(target['geometry']),0))

    def test_source_boundary_landing_and_candidates_all_eight(self):
        candidates=json.loads((ROOT/'data/demo/checkpoint_candidates.json').read_text('utf-8'))
        self.assertEqual(set(candidates),set(self.floors))
        for code, data in self.floors.items():
            self.assertTrue(candidates[code])
            self.assertTrue(all(not c['active'] and not c['verified'] for c in candidates[code]))
            point=target_access_point(data['features'],'LIFT_A')
            self.assertTrue(validate_point(data['features'],point))
        self.assertEqual(len(connector_links(self.floors,self.links)),7)

    def test_real_source_intra_and_all_cross_floor_pairs(self):
        points={code:target_access_point(d['features'],'LIFT_A') for code,d in self.floors.items()}
        for code, data in self.floors.items():
            walkable=walkable_geometry(data['features'])
            start=list(walkable.representative_point().coords[0])
            result=route_floor(data['features'],start,points[code])
            self.assertTrue(all(walkable.covers(LineString([a,b])) for a,b in zip(result,result[1:])),code)
        for first in self.floors:
            for last in self.floors:
                result=route_building(self.floors,first,points[first],last,points[last],self.links,cart=True)
                self.assertTrue(result['segments'])
                self.assertTrue(all(s['connector']['type']=='elevator' for s in result['segments'] if 'connector' in s))
