import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
import struct

from shapely import from_wkb
from shapely.geometry import shape, mapping as geometry_mapping
from shapely.ops import unary_union

PATTERN = re.compile(r"floor_map_(FB|F(?:0|[1-9][0-9]*)|B[1-9][0-9]*)\.(gpkg|geojson)\Z")
MAX_BYTES = 25 * 1024 * 1024
MAX_FEATURES = 10000
MAX_COORDINATES = 250000
ROLES = {
    'tenant': 'unit', 'unit': 'unit', 'shop': 'unit', 'event_hall': 'unit',
    'circulation': 'corridor', 'corridor': 'corridor', 'walkable': 'corridor',
    'wall': 'obstacle', 'obstacle': 'obstacle', 'restricted': 'obstacle', 'service': 'obstacle',
    'well': 'obstacle', 'goods_lift_zone': 'obstacle', 'technical': 'obstacle',
    'lift_bank': 'connector', 'elevator': 'connector', 'escalator': 'connector', 'escape_stair': 'connector', 'stairs': 'connector', 'connector': 'connector',
    'wc': 'poi', 'atm': 'poi', 'information': 'poi', 'facility': 'poi', 'poi': 'poi',
    'entrance': 'access', 'access': 'access', 'accesspoint': 'access',
    'route': 'route', 'connection': 'route', 'shared_landing': 'route', 'approach_route': 'route', 'floor': 'floor', 'building': 'floor', 'checkpoint': 'checkpoint',
}


def parse_floor_filename(filename):
    if not isinstance(filename, str) or not PATTERN.fullmatch(filename):
        raise ValueError('Filename must be floor_map_<FLOOR>.gpkg or .geojson; FLOOR is FB, F0, F1… or B1… (case-sensitive).')
    return PATTERN.fullmatch(filename).group(1)


def floor_order(code):
    if code == 'FB':
        return -1
    return int(code[1:]) * (-1 if code.startswith('B') else 1)


def floor_summary(codes):
    codes = list(codes)
    for code in codes:
        parse_floor_filename('floor_map_' + code + '.gpkg')
    unique = sorted(set(codes), key=lambda c: (floor_order(c), c))
    above = [int(c[1:]) for c in unique if c.startswith('F') and c != 'FB']
    # Bound output even for a valid filename containing a very large floor number.
    missing = [f'F{i}' for i in range(min(above), max(above) + 1) if f'F{i}' not in unique] if above and max(above) - min(above) < 10000 else []
    return {'floors': unique, 'count': len(unique) - int('FB' in unique and 'B1' in unique), 'highest': f'F{max(above)}' if above else None, 'missing': missing,
            'basements': [c for c in unique if c == 'FB' or c.startswith('B')],
            'warnings': (['FB and B1 are basement aliases; confirm numbering.'] if 'FB' in unique and 'B1' in unique else []) + (['Duplicate floor codes.'] if len(unique) != len(codes) else [])}


def _identifier(name):
    return '"' + name.replace('"', '""') + '"'


def read_gpkg(path):
    """Return raw layer/features with no schema normalization or source modification."""
    path = Path(path)
    with path.open('rb') as source:
        if source.read(16) != b'SQLite format 3\0':
            raise ValueError('GeoPackage has an invalid SQLite signature.')
    connection = sqlite3.connect(path.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
    connection.row_factory = sqlite3.Row
    connection.execute('PRAGMA query_only=ON')
    connection.execute('PRAGMA trusted_schema=OFF')
    budget = [0]
    def progress():
        budget[0] += 1
        return int(budget[0] > 5000)
    connection.set_progress_handler(progress, 1000)
    try:
        appid = connection.execute('PRAGMA application_id').fetchone()[0]
        if appid not in (0x47504B47, 0x47503130):
            raise ValueError('SQLite file is not a GeoPackage (application_id).')
        rows = connection.execute('SELECT c.table_name,g.column_name,g.srs_id FROM gpkg_contents c JOIN gpkg_geometry_columns g ON c.table_name=g.table_name WHERE c.data_type=\'features\'').fetchall()
        if not rows or len(rows) > 64:
            raise ValueError('GeoPackage requires 1–64 feature layers.')
        result = []
        for table, column, srs in rows:
            schema = connection.execute('SELECT type FROM sqlite_master WHERE name=?', (table,)).fetchone()
            if not schema or schema[0] != 'table':
                raise ValueError('Geometry layer must be a table, never a view.')
            items = connection.execute(f'SELECT * FROM {_identifier(table)} LIMIT {MAX_FEATURES + 1}').fetchall()
            if len(result) + len(items) > MAX_FEATURES:
                raise ValueError('Feature count exceeds 10000.')
            for row in items:
                blob = row[column]
                if not isinstance(blob, bytes) or len(blob) < 9 or blob[:2] != b'GP' or blob[2] != 0:
                    raise ValueError(f'{table}: invalid GeoPackage geometry header.')
                flags = blob[3]
                envelope = (flags >> 1) & 7
                if envelope > 4 or flags & 0b11100000:
                    raise ValueError('Unsupported GeoPackage geometry flags.')
                embedded_srs = struct.unpack(('<' if flags & 1 else '>') + 'i', blob[4:8])[0]
                if embedded_srs != srs:
                    raise ValueError(f'{table}: geometry CRS conflicts with layer CRS.')
                offset = 8 + (0, 32, 48, 48, 64)[envelope]
                geometry = from_wkb(blob[offset:])
                properties = {k: row[k] for k in row.keys() if k != column}
                properties['_layer'] = table
                properties['_srs_id'] = srs
                result.append({'type': 'Feature', 'geometry': geometry_mapping(geometry), 'properties': properties})
        return result
    except (sqlite3.Error, TypeError, IndexError) as error:
        raise ValueError(f'Invalid GeoPackage schema: {error}') from error
    finally:
        connection.close()


def _json_limits(value, depth=0, count=None):
    count = count if count is not None else [0]
    if depth > 32:
        raise ValueError('JSON nesting exceeds 32 levels.')
    count[0] += 1
    if count[0] > 2000000:
        raise ValueError('JSON item limit exceeded.')
    if isinstance(value, dict):
        for item in value.values():
            _json_limits(item, depth + 1, count)
    elif isinstance(value, list):
        for item in value:
            _json_limits(item, depth + 1, count)
    elif isinstance(value, float) and not math.isfinite(value):
        raise ValueError('Non-finite numbers are not allowed.')
    elif isinstance(value, str) and (len(value) > 20000 or re.search(r'<\s*/?\s*[a-z!]|javascript:', value, re.I)):
        raise ValueError('HTML/script content or oversized text is not allowed in GIS properties.')


def import_floor(path, filename=None, mapping=None):
    path = Path(path)
    filename = filename if filename is not None else path.name
    floor = parse_floor_filename(filename)
    if not path.is_file() or path.stat().st_size > MAX_BYTES or path.stat().st_size == 0:
        raise ValueError('GIS file must exist and contain 1–25 MiB.')
    try:
        if filename.endswith('.gpkg'):
            features = read_gpkg(path)
        else:
            payload = json.loads(path.read_text('utf-8'), parse_constant=lambda x: (_ for _ in ()).throw(ValueError('Non-finite JSON number.')))
            if not isinstance(payload, dict) or payload.get('type') != 'FeatureCollection' or not isinstance(payload.get('features'), list):
                raise ValueError('GeoJSON must be a FeatureCollection.')
            _json_limits(payload)
            features = payload['features']
        return normalize_floor(features, floor, mapping, hashlib.sha256(path.read_bytes()).hexdigest())
    except (json.JSONDecodeError, UnicodeError, RecursionError) as error:
        raise ValueError(f'Invalid GeoJSON: {error}') from error
    except Exception as error:
        if isinstance(error, ValueError):
            raise
        raise ValueError(f'Invalid GIS geometry: {error}') from error


def normalize_floor(features, floor, profile=None, source_hash=''):
    profile = profile or {}
    if not isinstance(profile, dict):
        raise ValueError('Mapping must be an object.')
    if not features or len(features) > MAX_FEATURES:
        raise ValueError('GIS requires 1–10000 features.')
    errors, warnings, normalized, ids, coordinates = [], [], [], set(), 0
    for feature in features:
        if not isinstance(feature, dict) or feature.get('type') != 'Feature' or not isinstance(feature.get('properties'), dict):
            raise ValueError('Each feature requires type, geometry and properties.')
        p = dict(feature['properties'])
        _json_limits(p)
        for field in ('floorId', 'floor', 'floor_id'):
            if p.get(field) not in (None, '', floor):
                raise ValueError(f'Feature floor metadata {p[field]} conflicts with filename {floor}.')
        fid = str(p.get(profile.get('id', 'id'), p.get('featureId', feature.get('id', ''))))
        if not fid or len(fid) > 150 or fid in ids:
            raise ValueError(f'Missing, oversized or duplicate feature ID: {fid}.')
        ids.add(fid)
        raw_role = p.get(profile.get('role', 'role'), '')
        role = profile.get('roles', {}).get(raw_role, profile.get('layers', {}).get(p.get('_layer'), ROLES.get(str(raw_role).lower())))
        if role not in set(ROLES.values()):
            errors.append(f'{fid}: unknown role {raw_role}; map this role/layer before publishing.')
            role = 'unknown'
        geom = shape(feature.get('geometry'))
        if geom.is_empty or not geom.is_valid:
            errors.append(f'{fid}: invalid or empty geometry; repair in source GIS.')
        if geom.geom_type not in ('Point', 'MultiPoint', 'LineString', 'MultiLineString', 'Polygon', 'MultiPolygon'):
            raise ValueError(f'{fid}: unsupported geometry type.')
        def scan(value):
            nonlocal coordinates
            if isinstance(value, (list, tuple)):
                for item in value:
                    scan(item)
            elif isinstance(value, (float, int)):
                coordinates += 1
                if not math.isfinite(value) or abs(value) > 1e9:
                    raise ValueError(f'{fid}: invalid coordinate.')
        scan(feature['geometry']['coordinates'])
        if coordinates > MAX_COORDINATES * 3:
            raise ValueError('GIS coordinate limit exceeded.')
        if role in ('unit', 'corridor') and geom.geom_type not in ('Polygon', 'MultiPolygon'):
            errors.append(f'{fid}: {role} must be polygonal.')
        p.update(id=fid, floor=floor, floorId=floor, name=str(p.get(profile.get('name', 'name'), fid) or fid), role=role, source_role=raw_role)
        if raw_role in ('connection', 'shared_landing', 'approach_route'):
            warnings.append(f'{fid}: source auxiliary approach/landing retained; not added to public walkable area.')
        if role == 'connector':
            p['connector_type'] = 'elevator' if raw_role in ('lift_bank', 'elevator') else ('escalator' if raw_role == 'escalator' else 'stairs')
            p['connector_id'] = p.get('connectorId') or p.get('core_id') or None
        if role in ('checkpoint', 'access', 'connector'):
            p['status'] = 'CANDIDATE'
            p['verified'] = False
            p['active'] = False
        normalized.append({'type': 'Feature', 'id': fid, 'geometry': feature['geometry'], 'properties': p})
    geometries = [(f, shape(f['geometry'])) for f in normalized]
    units = [(f, g) for f, g in geometries if f['properties']['role'] == 'unit' and g.is_valid]
    for i, (a, ga) in enumerate(units):
        for b, gb in units[i+1:]:
            if ga.intersection(gb).area > 1e-6:
                errors.append(f'Unit overlap: {a["id"]} / {b["id"]}.')
    corridors = [g for f, g in geometries if f['properties']['role'] == 'corridor' and g.is_valid]
    if not corridors:
        errors.append('Missing walkable/corridor polygons; routing publish is blocked.')
    else:
        walkable = unary_union(corridors)
        if walkable.geom_type == 'MultiPolygon':
            errors.append(f'Walkable topology has {len(walkable.geoms)} disconnected components; routing publish is blocked.')
        for f, g in geometries:
            if f['properties']['role'] in ('unit', 'obstacle') and g.is_valid and walkable.intersection(g).area > 1e-6:
                errors.append(f'{f["id"]}: walkable overlaps occupied/obstacle geometry.')
    if not any(f['properties']['role'] == 'connector' for f in normalized):
        errors.append('Missing vertical connector; multi-floor routing publish is blocked.')
    warnings.append('UNVERIFIED: doors, QR locations, operating directions, public accessibility and metres require field verification.')
    bounds = unary_union([g for _, g in geometries if not g.is_empty and g.is_valid]).bounds
    return {'floor': floor, 'features': normalized, 'validation': {'errors': errors, 'warnings': warnings},
            'bounds': list(bounds), 'units': 'relative map units', 'source_hash': source_hash}
