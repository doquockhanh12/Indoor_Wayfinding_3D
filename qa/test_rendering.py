import copy
import json
import unittest
from pathlib import Path
from shapely.geometry import Polygon, shape
from shapely.ops import unary_union
from wayfinding.gis.rendering import render_triangles

ROOT = Path(__file__).resolve().parents[1]


class RenderingAcceptance(unittest.TestCase):
    def test_every_source_polygon_is_exactly_covered_without_filling_holes(self):
        count = 0
        for path in (ROOT/'data/demo').glob('floor_map_*.geojson'):
            for feature in json.loads(path.read_text(encoding='utf-8'))['features']:
                count += 1
                original = copy.deepcopy(feature['geometry'])
                geometry = shape(original)
                polygons = [geometry] if geometry.geom_type == 'Polygon' else list(geometry.geoms) if geometry.geom_type == 'MultiPolygon' else []
                triangles = render_triangles(original)
                self.assertEqual(len(triangles), len(polygons))
                for polygon, cells in zip(polygons, triangles):
                    cells = [Polygon(cell) for cell in cells]
                    with self.subTest(floor=path.stem, feature=feature['properties']['id']):
                        self.assertTrue(all(polygon.covers(cell) for cell in cells))
                        self.assertLess(polygon.symmetric_difference(unary_union(cells)).area, 1e-8)
                        self.assertAlmostEqual(sum(cell.area for cell in cells), polygon.area, places=7)
                self.assertEqual(feature['geometry'], original)
        self.assertEqual(count, 383)
