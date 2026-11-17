import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {extrusionGeometry} from '../static/wayfinding/mesh.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import * as THREE from 'three';
import {normalize,polygons,xyToWorld,routeDirection,remainingDistance,sortFloors,qrId,qrRevision,unitColors,floorOrder,labelFits} from '../static/wayfinding/core.js';
test('XY maps to x,height,-y; floor order remains numeric and dynamic',()=>{assert.deepEqual(xyToWorld([12,34],5),[12,5,-34]);assert.deepEqual(sortFloors([{code:'F10'},{code:'FB'},{code:'F2'},{code:'B2'}]).map(f=>f.code),['B2','FB','F2','F10']);assert.deepEqual(routeDirection([[1,2],[1,2],[3,5]]),[2,3]);});
test('accent insensitive search and QR checkpoint/revision links',()=>{globalThis.location={origin:'http://localhost'};assert.equal(normalize('ĐÔNG HẢI'),'dong hai');assert.equal(qrId('http://localhost/?checkpoint=47&revision=3'),'47');assert.equal(qrRevision('http://localhost/?checkpoint=47&revision=3'),'3');assert.equal(qrId('47'),'47');});
test('remaining route distance decreases and reaches true zero',()=>{const route={distance:30,segments:[{floor:'F1',points:[[0,0],[10,0],[10,10]]},{floor:'F2',points:[[5,5],[15,5]]}]};assert.equal(remainingDistance(route,{floor:'F1',point:[0,0]}),30);assert.equal(remainingDistance(route,{floor:'F1',point:[10,5]}),15);assert.equal(remainingDistance(route,{floor:'F2',point:[15,5]}),0);});
test('Three triangulation preserves a polygon hole and all multipart geometry',()=>{const geometry={type:'MultiPolygon',coordinates:[[[[0,0],[10,0],[10,10],[0,10],[0,0]],[[3,3],[7,3],[7,7],[3,7],[3,3]]],[[[20,0],[24,0],[24,4],[20,4],[20,0]]]]};let area=0;for(const polygon of polygons(geometry)){const shape=new THREE.Shape(polygon[0].map(p=>new THREE.Vector2(...p)));for(const hole of polygon.slice(1))shape.holes.push(new THREE.Path(hole.map(p=>new THREE.Vector2(...p))));const mesh=new THREE.ShapeGeometry(shape),pos=mesh.attributes.position,index=mesh.index;for(let i=0;i<index.count;i+=3){const a=new THREE.Vector2(pos.getX(index.getX(i)),pos.getY(index.getX(i))),b=new THREE.Vector2(pos.getX(index.getX(i+1)),pos.getY(index.getX(i+1))),c=new THREE.Vector2(pos.getX(index.getX(i+2)),pos.getY(index.getX(i+2)));area+=Math.abs(b.sub(a).cross(c.sub(a)))/2;}mesh.dispose();}assert.equal(area,100);});
test('shipped role surfaces stay separate and styles contain no gradients',async()=>{const [owner,admin,css]=await Promise.all(['templates/owner.html','templates/admin.html','static/wayfinding/app.css'].map(p=>readFile(new URL('../'+p,import.meta.url),'utf8')));assert.doesNotMatch(owner,/panel-maps|map-files|cp-form|checkpoint-map/);assert.doesNotMatch(admin,/invite-form|admin-accounts/);assert.doesNotMatch(css,/gradient\(/);});
test('adjacent units use distinct stable colors across a floor',()=>{const features=Array.from({length:20},(_,i)=>({id:String(i),properties:{role:'unit'},geometry:{type:'Polygon',coordinates:[[[i,0],[i+1,0],[i+1,1],[i,1],[i,0]]]}}));const colors=unitColors(features);for(let i=1;i<20;i++)assert.notEqual(colors.get(String(i)),colors.get(String(i-1)));assert.deepEqual(unitColors([...features].reverse()),colors);assert.ok(floorOrder('F2')>floorOrder('FB'));assert.ok(floorOrder('F2')<floorOrder('F7'));});

test('labels reject overlap, enclosing rectangles and insufficient spacing',()=>{const occupied=[{left:10,right:30,top:10,bottom:20}];assert.equal(labelFits({left:20,right:40,top:15,bottom:25},occupied),false);assert.equal(labelFits({left:0,right:100,top:0,bottom:100},occupied),false);assert.equal(labelFits({left:31,right:40,top:10,bottom:20},occupied),false);assert.equal(labelFits({left:34,right:44,top:10,bottom:20},occupied),true);assert.equal(labelFits({left:10,right:30,top:24,bottom:34},occupied),true);});

test('all 383 original demo features preserve area through Three triangulation',async()=>{
 const root=fileURLToPath(new URL('../',import.meta.url));
 const python=process.env.PYTHON||(process.platform==='win32'?'.venv/Scripts/python.exe':'.venv/bin/python');
 const derived=JSON.parse(execFileSync(python,['-c',"import json;from pathlib import Path;from wayfinding.gis.rendering import render_triangles;print(json.dumps({p.stem:[render_triangles(f['geometry']) for f in json.loads(p.read_text(encoding='utf-8'))['features']] for p in Path('data/demo').glob('floor_map_*.geojson')}))"],{cwd:root,encoding:'utf8',maxBuffer:20*1024*1024}));
 let features=0;const ringArea=ring=>Math.abs(ring.reduce((sum,p,i)=>{const q=ring[(i+1)%ring.length];return sum+p[0]*q[1]-q[0]*p[1];},0))/2;
 for(const floor of ['FB','F1','F2','F3','F4','F5','F6','F7']){
  const data=JSON.parse(await readFile(new URL('../data/demo/floor_map_'+floor+'.geojson',import.meta.url),'utf8'));
  for(const [fi,f] of data.features.entries()){features++;for(const [pi,poly] of polygons(f.geometry).entries()){
   if(!poly[0]?.length)continue;
   const origin=poly[0][0],local=poly.map(r=>r.map(p=>[p[0]-origin[0],p[1]-origin[1]]));
   const triangles=derived['floor_map_'+floor][fi][pi],depth=1;
   const geometry=extrusionGeometry(THREE,poly,triangles,origin,depth),pos=geometry.attributes.position;let actual=0;
   for(let i=0;i<triangles.length*6;i+=6){assert.equal(pos.getY(i),depth);assert.equal(pos.getY(i+3),0);actual+=Math.abs((pos.getX(i+1)-pos.getX(i))*(pos.getZ(i+2)-pos.getZ(i))-(pos.getZ(i+1)-pos.getZ(i))*(pos.getX(i+2)-pos.getX(i)))/2;}
   const expected=ringArea(local[0])-local.slice(1).reduce((sum,r)=>sum+ringArea(r),0);assert.ok(Math.abs(actual-expected)<Math.max(1e-5,expected*1e-5),floor+':'+(f.id||f.properties.id));geometry.dispose();
  }}
 }
 assert.equal(features,383);
});
