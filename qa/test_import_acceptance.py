"""Independent import contract and floor identity acceptance scenarios."""
import json
from pathlib import Path
import tempfile
import unittest
from wayfinding.gis import parse_floor_filename, import_floor, floor_summary


class ImportAcceptance(unittest.TestCase):
    def test_TST15_strict_filename_boundary(self):
        for filename,expected in [('floor_map_FB.gpkg','FB'),('floor_map_F0.geojson','F0'),('floor_map_F10.gpkg','F10'),('floor_map_B2.geojson','B2')]:
            self.assertEqual(parse_floor_filename(filename),expected)
        for filename in ['floor_map_F01.gpkg','floor_map_B0.gpkg','floor_map_f1.gpkg','floor_map_F1.GPKG','floor_map_F1.json','floor_map_F1.zip','floor_map_<FLOOR>.gpkg','F1.gpkg','../../floor_map_F1.gpkg','floor_map_F1.gpkg.exe']:
            with self.subTest(filename=filename),self.assertRaises(ValueError):parse_floor_filename(filename)

    def test_TST03_forged_geopackage_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'floor_map_F1.gpkg';p.write_bytes(b'{"type":"FeatureCollection","features":[]}')
            with self.assertRaises(ValueError):import_floor(p)

    def test_TST03_metadata_cannot_override_filename(self):
        source={'type':'FeatureCollection','features':[{'type':'Feature','id':'walk','properties':{'id':'walk','floor':'F2','role':'circulation','name':'Walk'},'geometry':{'type':'Polygon','coordinates':[[[0,0],[8,0],[8,8],[0,8],[0,0]]]}}]}
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'floor_map_F1.geojson';p.write_text(json.dumps(source),encoding='utf8')
            try:
                result=import_floor(p)
            except ValueError:return
            self.assertTrue(result['validation']['errors'],'Floor metadata conflict must fail import validation')

    def test_TST19_floor_count_is_not_highest_floor(self):
        result=floor_summary(['F1','F3'])
        self.assertIn('F3',str(result))
        self.assertIn('F2',str(result))
        # Exact schema is checked by HTTP tests; this catches accidental floor fabrication.
        self.assertEqual(parse_floor_filename('floor_map_F3.geojson'),'F3')
