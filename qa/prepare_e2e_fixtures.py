"""Isolated changed-source fixtures for acceptance; never edits the original Final Map."""
import json, sqlite3, struct, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from shapely.geometry import shape, mapping
from shapely.affinity import scale
from wayfinding.gis import import_floor
root=Path(__file__).resolve().parents[1]
out=root/'qa/fixtures';out.mkdir(exist_ok=True)
data=json.loads((root/'data/demo/floor_map_F5.geojson').read_text(encoding='utf8'))
unit=next(f for f in data['features'] if f['properties'].get('role')=='tenant')
unit['geometry']=mapping(scale(shape(unit['geometry']),xfact=.95,yfact=.95,origin='centroid'))
directory=out/'changed_F5';directory.mkdir(exist_ok=True)
p=directory/'floor_map_F5.geojson';p.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
assert not import_floor(p)['validation']['errors']
gpkg=directory/'floor_map_F5.gpkg'
if not gpkg.exists():
    with sqlite3.connect(gpkg) as db:
        db.executescript('''PRAGMA application_id=1196444487;
        CREATE TABLE gpkg_spatial_ref_sys(srs_name TEXT NOT NULL,srs_id INTEGER PRIMARY KEY,organization TEXT NOT NULL,organization_coordsys_id INTEGER NOT NULL,definition TEXT NOT NULL,description TEXT);
        INSERT INTO gpkg_spatial_ref_sys VALUES('Undefined Cartesian',-1,'NONE',-1,'undefined','Relative source coordinates, not metres');
        CREATE TABLE gpkg_contents(table_name TEXT PRIMARY KEY,data_type TEXT NOT NULL,identifier TEXT,description TEXT DEFAULT '',last_change DATETIME DEFAULT CURRENT_TIMESTAMP,min_x DOUBLE,min_y DOUBLE,max_x DOUBLE,max_y DOUBLE,srs_id INTEGER);
        CREATE TABLE gpkg_geometry_columns(table_name TEXT,column_name TEXT,geometry_type_name TEXT,srs_id INTEGER,z INTEGER,m INTEGER,PRIMARY KEY(table_name,column_name));
        CREATE TABLE features(fid INTEGER PRIMARY KEY,id TEXT,name TEXT,role TEXT,floor TEXT,core_id TEXT,geom BLOB);
        INSERT INTO gpkg_contents(table_name,data_type,identifier,srs_id) VALUES('features','features','Acceptance F5 geometry change',-1);
        INSERT INTO gpkg_geometry_columns VALUES('features','geom','GEOMETRY',-1,0,0);''')
        for f in data['features']:
            props=f['properties'];g=shape(f['geometry'])
            db.execute('INSERT INTO features(id,name,role,floor,core_id,geom) VALUES(?,?,?,?,?,?)',(*[props.get(k,'') for k in ('id','name','role','floor','core_id')],b'GP\x00\x01'+struct.pack('<i',-1)+g.wkb))
assert not import_floor(gpkg)['validation']['errors']
(out/'wrong_name.geojson').write_text(json.dumps(data),encoding='utf8')
print(json.dumps({'changed_feature':unit['properties']['id'],'changed_gpkg':str(gpkg),'source_modified':False}))
