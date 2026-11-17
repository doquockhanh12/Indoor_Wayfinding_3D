"""Polygon-constrained triangle/portal graph, A*, and explicit vertical links."""
from functools import lru_cache
import heapq
import math
import json

from shapely import constrained_delaunay_triangles, from_wkb
from shapely.geometry import Point, LineString, shape
from shapely.ops import unary_union, nearest_points
from shapely.prepared import prep


def walkable_geometry(features):
    spatial = [(f['properties']['role'], f['geometry']) for f in features if f['properties']['role'] in ('corridor','unit','obstacle','connector')]
    return _walkable_geojson(json.dumps(spatial, separators=(',',':')))


@lru_cache(maxsize=20)
def _walkable_geojson(serialized):
    spatial = json.loads(serialized)
    corridors = tuple(shape(geometry).wkb for role,geometry in spatial if role == 'corridor')
    if not corridors:
        raise ValueError('Missing walkable polygons.')
    blocked = tuple(shape(geometry).wkb for role,geometry in spatial if role in ('unit', 'obstacle', 'connector') and geometry['type'] in ('Polygon', 'MultiPolygon'))
    return _walkable(corridors,blocked)


@lru_cache(maxsize=20)
def _walkable(corridors,blocked):
    geometry = unary_union([from_wkb(wkb) for wkb in corridors])
    return geometry.difference(unary_union([from_wkb(wkb) for wkb in blocked])) if blocked else geometry


def validate_point(features, point):
    try:
        return len(point) == 2 and all(math.isfinite(float(v)) for v in point) and walkable_geometry(features).covers(Point(point))
    except (ValueError, TypeError, OverflowError):
        return False


@lru_cache(maxsize=20)
def _graph(wkb):
    walkable = from_wkb(wkb)
    triangles = list(constrained_delaunay_triangles(walkable).geoms)
    if len(triangles)>15000:
        raise ValueError('Routing mesh exceeds 15000 triangles; simplify the source outside this application.')
    nodes, edges, portals, cells = [], [], {}, []
    def node(point):
        nodes.append(list(point))
        edges.append([])
        return len(nodes)-1
    def connect(a, b):
        if not walkable.covers(LineString([nodes[a],nodes[b]])):
            return
        cost = math.dist(nodes[a], nodes[b])
        edges[a].append([b, cost])
        edges[b].append([a, cost])
    for triangle in triangles:
        if not walkable.covers(triangle):
            continue
        center = node(triangle.centroid.coords[0])
        local = [center]
        vertices = list(triangle.exterior.coords)
        for a, b in zip(vertices, vertices[1:]):
            key = tuple(sorted((tuple(a), tuple(b))))
            if key not in portals:
                portals[key] = node(((a[0]+b[0])/2, (a[1]+b[1])/2))
            portal = portals[key]
            connect(center, portal)
            local.append(portal)
        cells.append({'geometry': triangle.__geo_interface__, 'nodes': local})
    return {'nodes': nodes, 'edges': edges, 'cells': cells, 'method': 'constrained triangles and shared-edge portals'}


def build_graph(features):
    return _graph(walkable_geometry(features).wkb)


def shortest_path(graph, start, goal, dijkstra=False):
    nodes, edges = graph['nodes'], graph['edges']
    pending = [(0.0, 0.0, start)]
    costs, previous = {start: 0.0}, {}
    while pending:
        _, cost, current = heapq.heappop(pending)
        if cost > costs[current] + 1e-10:
            continue
        if current == goal:
            result = [goal]
            while result[-1] != start:
                result.append(previous[result[-1]])
            return list(reversed(result)), cost
        for other, weight in edges[current]:
            if weight < 0 or not math.isfinite(weight):
                raise ValueError('Graph has an invalid edge cost.')
            candidate = cost + weight
            if candidate + 1e-10 < costs.get(other, math.inf):
                costs[other], previous[other] = candidate, current
                heuristic = 0 if dijkstra else math.dist(nodes[other], nodes[goal])
                heapq.heappush(pending, (candidate + heuristic, candidate, other))
    raise ValueError('No walkable route joins these points; disconnected topology or blocked access.')


def theta_star(graph, start, goal, walkable):
    """Any-angle A* over the triangle/portal mesh using prepared line-of-sight checks."""
    nodes, edges = graph['nodes'], graph['edges']
    prepared = prep(walkable)
    los_cache = {}

    def has_los(u, v):
        key = (u, v) if u < v else (v, u)
        cached = los_cache.get(key)
        if cached is None:
            cached = prepared.covers(LineString([nodes[u], nodes[v]]))
            los_cache[key] = cached
        return cached

    pending = [(0.0, 0.0, start)]
    costs, previous = {start: 0.0}, {start: start}
    closed = set()
    while pending:
        _, cost, current = heapq.heappop(pending)
        if current in closed:
            continue
        closed.add(current)
        if current == goal:
            result = [goal]
            while result[-1] != start:
                result.append(previous[result[-1]])
            return list(reversed(result)), cost
        parent = previous[current]
        for other, weight in edges[current]:
            if weight < 0 or not math.isfinite(weight):
                raise ValueError('Graph has an invalid edge cost.')
            if other in closed:
                continue
            if parent != current and has_los(parent, other):
                candidate = costs[parent] + math.dist(nodes[parent], nodes[other])
                next_parent = parent
            else:
                candidate = cost + weight
                next_parent = current
            if candidate + 1e-10 < costs.get(other, math.inf):
                costs[other] = candidate
                previous[other] = next_parent
                heuristic = math.dist(nodes[other], nodes[goal])
                heapq.heappush(pending, (candidate + heuristic, candidate, other))
    raise ValueError('No walkable route joins these points; disconnected topology or blocked access.')


def _attach(graph, point):
    index = len(graph['nodes'])
    graph['nodes'].append(list(point))
    graph['edges'].append([])
    for cell in graph['cells']:
        if shape(cell['geometry']).covers(Point(point)):
            for other in cell['nodes']:
                cost = math.dist(point, graph['nodes'][other])
                graph['edges'][index].append([other, cost])
                graph['edges'][other].append([index, cost])
    if not graph['edges'][index]:
        raise ValueError('Point has no graph anchor in the walkable mesh.')
    return index


def route_floor(features, start, end):
    walkable = walkable_geometry(features)
    if not walkable.covers(Point(start)) or not walkable.covers(Point(end)):
        raise ValueError('Route endpoints must lie on the walkable area, outside units, walls and shafts.')
    return [list(point) for point in _route_geometry(walkable.wkb,tuple(start),tuple(end))]


@lru_cache(maxsize=2048)
def _route_geometry(wkb,start,end):
    walkable = from_wkb(wkb)
    if tuple(start) == tuple(end):
        return [list(start)]
    if walkable.covers(LineString([start, end])):
        return [list(start), list(end)]
    base = _graph(wkb)
    graph = {'nodes': [p[:] for p in base['nodes']], 'edges': [e[:] for e in base['edges']], 'cells': base['cells']}
    a, b = _attach(graph, start), _attach(graph, end)
    path, _ = theta_star(graph, a, b, walkable)
    points = [graph['nodes'][i] for i in path]
    result, current = [points[0]], 0
    while current < len(points)-1:
        following = len(points)-1
        while following > current+1 and not walkable.covers(LineString([points[current], points[following]])):
            following -= 1
        result.append(points[following])
        current = following
    return result


def target_access_point(features, feature_id):
    target = next((f for f in features if f['properties']['id'] == feature_id), None)
    if target is None:
        raise ValueError('Destination feature does not exist on this floor.')
    walkable = walkable_geometry(features)
    # A source-owned AccessPoint wins; geometric boundary access remains explicitly unverified.
    access = next((f for f in features if f['properties']['role'] == 'access' and (f['properties'].get('target_id') or f['properties'].get('targetFeatureId')) == feature_id and validate_point(features, list(shape(f['geometry']).representative_point().coords[0]))), None)
    if access:
        return list(shape(access['geometry']).representative_point().coords[0])
    geom = shape(target['geometry'])
    shared = geom.boundary.intersection(walkable) if geom.geom_type in ('Polygon', 'MultiPolygon') else geom.intersection(walkable)
    if shared.is_empty:
        raise ValueError(f'{feature_id}: no evidenced walkable boundary/AccessPoint; destination access is blocked.')
    if shared.geom_type.startswith('Multi') or shared.geom_type == 'GeometryCollection':
        shared = max(shared.geoms, key=lambda g: g.length)
    point = shared.interpolate(0.5, normalized=True) if shared.length else shared.representative_point()
    return list(point.coords[0])


def access_point_info(features, feature_id):
    point = target_access_point(features, feature_id)
    source = next((f for f in features if f['properties']['role']=='access' and (f['properties'].get('target_id') or f['properties'].get('targetFeatureId'))==feature_id and list(shape(f['geometry']).representative_point().coords[0])==point),None)
    return {'point':point,'status':'SOURCE_ACCESS_UNVERIFIED' if source else 'BOUNDARY_CANDIDATE_UNVERIFIED','source_access_id':source['properties']['id'] if source else None,'verified':False}


def connector_links(floors, mapping):
    """Validate each explicit source ID+landing edge; never join floors by proximity."""
    links = []
    for item in mapping:
        if not isinstance(item, dict) or not item.get('evidence'):
            raise ValueError('Connector mapping requires explicit evidence.')
        ends = []
        for key in ('from', 'to'):
            endpoint = item.get(key, {})
            floor = endpoint.get('floor')
            if floor not in floors:
                raise ValueError('Mapped connector floor is not published in this building.')
            features = floors[floor]['features'] if isinstance(floors[floor], dict) else floors[floor]
            feature = next((f for f in features if f['properties']['id'] == endpoint.get('feature_id')), None)
            if feature is None or feature['properties']['role'] != 'connector':
                raise ValueError('Mapped connector feature is missing or has the wrong role.')
            if feature['properties'].get('connector_id') != item.get('connector_id'):
                raise ValueError('Connector identity conflicts with source core_id.')
            if feature['properties'].get('connector_type') != item.get('type'):
                raise ValueError('Connector type conflicts with source role.')
            point = endpoint.get('point')
            if not validate_point(features, point):
                raise ValueError('Connector landing is outside walkable area.')
            if shape(feature['geometry']).distance(Point(point)) > 1e-7:
                raise ValueError('Connector landing must touch the source connector boundary, not merely be nearby.')
            ends.append({'floor': floor, 'feature_id': endpoint['feature_id'], 'point': point})
        if ends[0]['floor'] == ends[1]['floor']:
            raise ValueError('Vertical connector cannot join a floor to itself.')
        floor_rank = lambda code: -1 if code=='FB' else int(code[1:]) * (-1 if code.startswith('B') else 1)
        available = sorted(floors,key=floor_rank)
        if abs(available.index(ends[0]['floor'])-available.index(ends[1]['floor'])) != 1 and item.get('type') != 'elevator':
            raise ValueError('Stair/escalator connectors must join adjacent published levels.')
        buildings = {floors[e['floor']].get('building_id') for e in ends if isinstance(floors[e['floor']],dict) and floors[e['floor']].get('building_id') is not None}
        if len(buildings)>1 or (item.get('building_id') is not None and buildings and item['building_id'] not in buildings):
            raise ValueError('Connector mapping cannot cross building identity.')
        links.append({**item, 'from': ends[0], 'to': ends[1], 'verified': False})
    return links


def route_building(floors, start_floor, start, end_floor, end, connectors, cart=False):
    if start_floor not in floors or end_floor not in floors:
        raise ValueError('Route floor is not published.')
    get = lambda code: floors[code]['features'] if isinstance(floors[code], dict) else floors[code]
    if start_floor == end_floor:
        points = route_floor(get(start_floor), start, end)
        return {'segments': [{'floor': start_floor, 'points': points}], 'distance': sum(math.dist(a,b) for a,b in zip(points,points[1:])), 'unverified': True, 'units': 'relative map units'}
    links = connector_links(floors, connectors)
    endpoints = [{'floor': start_floor, 'point': list(start)}, {'floor': end_floor, 'point': list(end)}]
    edges, geometry = [[], []], {}
    def edge(a,b,cost,segment):
        edges[a].append([b,cost]); geometry[(a,b)] = segment
    for link in links:
        if cart and link['type'] != 'elevator':
            continue
        a = len(endpoints); endpoints.extend([link['from'],link['to']]); edges.extend([[],[]])
        cost = float(link.get('cost', 15))
        if cost <= 0 or not math.isfinite(cost):
            raise ValueError('Vertical connector cost must be finite and positive.')
        edge(a,a+1,cost, {'floor': link['from']['floor'], 'points': [link['from']['point']], 'connector': link})
        if link.get('direction') == 'both':
            edge(a+1,a,cost, {'floor': link['to']['floor'], 'points': [link['to']['point']], 'connector': {**link,'from':link['to'],'to':link['from']}})
        elif link.get('direction') != 'from_to':
            raise ValueError('Connector mapping requires direction both or from_to.')
    for a, source in enumerate(endpoints):
        for b in range(a+1,len(endpoints)):
            target = endpoints[b]
            if source['floor'] != target['floor']:
                continue
            try:
                points = route_floor(get(source['floor']),source['point'],target['point'])
            except ValueError:
                continue
            cost = sum(math.dist(p,q) for p,q in zip(points,points[1:]))
            edge(a,b,cost,{'floor':source['floor'],'points':points})
            edge(b,a,cost,{'floor':source['floor'],'points':list(reversed(points))})
    # Zero is admissible across arbitrary XY registrations and explicit vertical costs.
    path, cost = shortest_path({'nodes': [e['point'] for e in endpoints], 'edges': edges},0,1,dijkstra=True)
    segments=[geometry[(a,b)] for a,b in zip(path,path[1:])]
    distance=sum(math.dist(a,b) for segment in segments for a,b in zip(segment['points'],segment['points'][1:]))
    return {'segments':segments, 'distance':distance, 'graph_cost':cost, 'unverified':True, 'units':'relative map units'}


def route_steps(segments, floors):
    """Decision points only; positive XY cross product means a left turn."""
    get=lambda code: floors[code]['features'] if isinstance(floors[code],dict) else floors[code]
    steps=[]
    distance_since=0.0
    walked=0.0
    total=sum(math.dist(a,b) for segment in segments for a,b in zip(segment['points'],segment['points'][1:]))
    def add(floor,point,kind,instruction,**extra):
        nonlocal distance_since
        step={'floor':floor,'x':point[0],'y':point[1],'type':kind,'instruction':instruction,'distance':distance_since,'remaining_distance':max(0,total-walked),**extra}
        steps.append(step);distance_since=0
    for index,segment in enumerate(segments):
        floor,points=segment['floor'],segment['points']
        if not points:
            continue
        if not steps:
            add(floor,points[0],'start','Bắt đầu theo hướng tuyến; hướng nhìn thực tế chưa xác định.')
        if segment.get('connector'):
            connector=segment['connector'];target=connector['to']['floor'];name=next((f['properties']['name'] for f in get(floor) if f['properties']['id']==connector['from']['feature_id']),connector['connector_id'])
            add(floor,points[-1],'connector',f'Đến {name}. Xác nhận chuyển tới tầng {target}; kết nối demo chưa khảo sát.',connector=connector,target_floor=target)
            endpoint=connector['to']['point']
            add(target,endpoint,'floor_arrival',f'Xác nhận đã đến tầng {target}, tiếp tục theo hướng tuyến.',connector=connector)
            continue
        for i in range(1,len(points)):
            length=math.dist(points[i-1],points[i]);distance_since+=length;walked+=length
            if i==len(points)-1:
                continue
            a,b,c=points[i-1],points[i],points[i+1]
            incoming=(b[0]-a[0],b[1]-a[1]);outgoing=(c[0]-b[0],c[1]-b[1])
            if not math.hypot(*incoming) or not math.hypot(*outgoing):
                continue
            cross=incoming[0]*outgoing[1]-incoming[1]*outgoing[0]
            dot=incoming[0]*outgoing[0]+incoming[1]*outgoing[1]
            angle=math.degrees(math.atan2(cross,dot))
            if abs(angle)<25:
                continue
            turn='trái' if angle>0 else 'phải'
            landmark=None
            walkable=walkable_geometry(get(floor))
            candidates=[]
            for feature in get(floor):
                p=feature['properties']
                if p['role'] not in ('connector','poi','access'):
                    continue
                try: anchor=target_access_point(get(floor),p['id'])
                except ValueError:continue
                distance=math.dist(b,anchor)
                if distance<=8 and (distance==0 or walkable.covers(LineString([b,anchor]))):
                    candidates.append((distance,p))
            if candidates:
                landmark=min(candidates,key=lambda item:item[0])[1]
            text=f'Gần {landmark["name"]}, rẽ {turn}.' if landmark else f'Đi {distance_since:.1f} đơn vị sơ đồ, rẽ {turn} theo tuyến.'
            add(floor,b,'turn',text,turn='left' if angle>0 else 'right',landmark_id=landmark['id'] if landmark else None,angle=angle)
        next_connector=index+1<len(segments) and segments[index+1].get('connector')
        if not next_connector and index==len(segments)-1:
            add(floor,points[-1],'destination','Đến điểm tiếp cận đích demo; vị trí cửa thật chưa được khảo sát.')
    return steps
