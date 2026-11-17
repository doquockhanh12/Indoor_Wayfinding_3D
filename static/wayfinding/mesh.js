export function extrusionGeometry(T, polygon, triangles, center, depth) {
 const vertices=[];
 const vertex=(p,z)=>vertices.push(p[0]-center[0],z,-p[1]+center[1]);
 for(const triangle of triangles){
  let [a,b,c]=triangle;
  if((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])<0)[b,c]=[c,b];
  for(const p of [a,b,c])vertex(p,depth);
  for(const p of [c,b,a])vertex(p,0);
 }
 for(const ring of polygon)for(let i=1;i<ring.length;i++){
  const a=ring[i-1],b=ring[i];
  vertex(a,0);vertex(b,0);vertex(b,depth);
  vertex(a,0);vertex(b,depth);vertex(a,depth);
 }
 const geometry=new T.BufferGeometry();
 geometry.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
 geometry.computeVertexNormals();
 return geometry;
}
