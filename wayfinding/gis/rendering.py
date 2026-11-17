"""Derived rendering triangles; never modify source coordinates or source records."""
from functools import lru_cache
from shapely import constrained_delaunay_triangles, from_wkb
from shapely.geometry import shape


@lru_cache(maxsize=512)
def _triangles(wkb):
    geometry = from_wkb(wkb)
    if not geometry.is_valid:
        return []
    polygons = [geometry] if geometry.geom_type == 'Polygon' else list(geometry.geoms) if geometry.geom_type == 'MultiPolygon' else []
    return [[list(triangle.exterior.coords)[:3] for triangle in constrained_delaunay_triangles(polygon).geoms] for polygon in polygons]


def render_triangles(geometry):
    # Earcut can bridge a hole incorrectly in otherwise valid, tightly spaced source rings.
    return _triangles(shape(geometry).wkb)
