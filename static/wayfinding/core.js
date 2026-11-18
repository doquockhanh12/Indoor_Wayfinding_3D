export const $ = (id) => (typeof document !== 'undefined' ? document.getElementById(id) : null);
let csrf='';
let activeLoads=0,lottieAnim=null,loadTimer=null;
const LOADING_ANIMATION={v:'5.7.4',fr:60,ip:0,op:60,w:120,h:120,nm:'IndoorWayfindingLoader60fps',ddd:0,assets:[],layers:[
  {ddd:0,ind:1,ty:4,nm:'OuterRing',sr:1,ks:{o:{a:0,k:100},r:{a:1,k:[{t:0,s:[0],e:[360],i:{x:[0.5],y:[0.5]},o:{x:[0.5],y:[0.5]}},{t:60,s:[360]}]},p:{a:0,k:[60,60,0]},a:{a:0,k:[0,0,0]},s:{a:0,k:[100,100,100]}},ao:0,shapes:[{ty:'gr',it:[{d:1,ty:'el',s:{a:0,k:[86,86]},p:{a:0,k:[0,0]},nm:'E'},{ty:'st',c:{a:0,k:[0.235,0.553,0.737,1]},o:{a:0,k:100},w:{a:0,k:7},lc:2,lj:2,nm:'S'},{ty:'tm',s:{a:0,k:0},e:{a:1,k:[{t:0,s:[45],e:[78],i:{x:[0.42],y:[0]},o:{x:[0.58],y:[1]}},{t:30,s:[78],e:[45],i:{x:[0.42],y:[0]},o:{x:[0.58],y:[1]}},{t:60,s:[45]}]},o:{a:0,k:0},m:1,nm:'T'},{ty:'tr',p:{a:0,k:[0,0]},a:{a:0,k:[0,0]},s:{a:0,k:[100,100]},r:{a:0,k:0},o:{a:0,k:100}}],nm:'R1'}],ip:0,op:60,st:0},
  {ddd:0,ind:2,ty:4,nm:'MiddleRing',sr:1,ks:{o:{a:0,k:100},r:{a:1,k:[{t:0,s:[360],e:[0],i:{x:[0.5],y:[0.5]},o:{x:[0.5],y:[0.5]}},{t:60,s:[0]}]},p:{a:0,k:[60,60,0]},a:{a:0,k:[0,0,0]},s:{a:0,k:[100,100,100]}},ao:0,shapes:[{ty:'gr',it:[{d:1,ty:'el',s:{a:0,k:[60,60]},p:{a:0,k:[0,0]},nm:'E'},{ty:'st',c:{a:0,k:[0,0.753,0.937,1]},o:{a:0,k:100},w:{a:0,k:6},lc:2,lj:2,nm:'S'},{ty:'tm',s:{a:0,k:0},e:{a:0,k:65},o:{a:0,k:0},m:1,nm:'T'},{ty:'tr',p:{a:0,k:[0,0]},a:{a:0,k:[0,0]},s:{a:0,k:[100,100]},r:{a:0,k:0},o:{a:0,k:100}}],nm:'R2'}],ip:0,op:60,st:0},
  {ddd:0,ind:3,ty:4,nm:'InnerRing',sr:1,ks:{o:{a:0,k:100},r:{a:1,k:[{t:0,s:[0],e:[720],i:{x:[0.5],y:[0.5]},o:{x:[0.5],y:[0.5]}},{t:60,s:[720]}]},p:{a:0,k:[60,60,0]},a:{a:0,k:[0,0,0]},s:{a:0,k:[100,100,100]}},ao:0,shapes:[{ty:'gr',it:[{d:1,ty:'el',s:{a:0,k:[34,34]},p:{a:0,k:[0,0]},nm:'E'},{ty:'st',c:{a:0,k:[0,0.651,0.353,1]},o:{a:0,k:100},w:{a:0,k:5},lc:2,lj:2,nm:'S'},{ty:'tm',s:{a:0,k:0},e:{a:0,k:58},o:{a:0,k:0},m:1,nm:'T'},{ty:'tr',p:{a:0,k:[0,0]},a:{a:0,k:[0,0]},s:{a:0,k:[100,100]},r:{a:0,k:0},o:{a:0,k:100}}],nm:'R3'}],ip:0,op:60,st:0}
]};
function ensureLottie(){
  if(lottieAnim||typeof document==='undefined'||typeof window==='undefined'||!window.lottie)return;
  const container=$('loading-lottie');
  if(!container)return;
  lottieAnim=window.lottie.loadAnimation({container,renderer:'svg',loop:true,autoplay:true,animationData:LOADING_ANIMATION});
}
export function showLoading(text='Đang xử lý…',delayMs=0){
  if(typeof document==='undefined')return;
  const overlay=$('loading-overlay'),label=$('loading-text');
  if(!overlay)return;
  activeLoads++;
  if(label&&text)label.textContent=text;
  const open=()=>{ensureLottie();overlay.hidden=false;lottieAnim?.play();};
  if(delayMs>0){if(!loadTimer)loadTimer=setTimeout(()=>{loadTimer=null;if(activeLoads>0)open();},delayMs);}
  else{clearTimeout(loadTimer);loadTimer=null;open();}
}
export function hideLoading(){
  if(typeof document==='undefined')return;
  activeLoads=Math.max(0,activeLoads-1);
  if(activeLoads>0)return;
  clearTimeout(loadTimer);loadTimer=null;
  const overlay=$('loading-overlay');
  if(overlay)overlay.hidden=true;
  lottieAnim?.pause();
}
export function confirmDialog({title='Xác nhận thao tác',message='',confirmText='Xác nhận',cancelText='Hủy',danger=false}={}){
  return choiceDialog({title,message,options:[{label:cancelText,value:false,cls:'small-button'},{label:confirmText,value:true,cls:danger?'small-button version-del':'primary'}],defaultValue:false});
}
export function choiceDialog({title='Lựa chọn',message='',options=[],defaultValue=null}={}){
  const dialog=$('popup-dialog');
  if(!dialog)return Promise.resolve(defaultValue);
  $('popup-title').textContent=title;
  $('popup-message').textContent=message;
  const box=$('popup-actions');
  box.replaceChildren();
  return new Promise(resolve=>{
    let settled=false;
    const finish=val=>{if(settled)return;settled=true;dialog.removeEventListener('cancel',onCancel);$('popup-close').onclick=null;if(dialog.open)dialog.close();resolve(val);};
    const onCancel=e=>{e.preventDefault();finish(defaultValue);};
    dialog.addEventListener('cancel',onCancel);
    $('popup-close').onclick=()=>finish(defaultValue);
    for(const opt of options){
      const btn=document.createElement('button');
      btn.type='button';
      btn.className=opt.cls||'small-button';
      btn.textContent=opt.label;
      btn.addEventListener('click',()=>finish(opt.value));
      box.append(btn);
    }
    dialog.showModal();
  });
}
export async function api(url, options={}) {
  const method=options.method||'GET';
  const show=options.loading!==false;
  if(show)showLoading(options.loadingText||(method==='GET'?'Đang tải dữ liệu…':'Đang xử lý yêu cầu…'),method==='GET'?260:150);
  try{
    const headers={...(options.body instanceof FormData?{}:{'Content-Type':'application/json'}),...options.headers};
    if(!['GET','HEAD'].includes(method))headers['X-CSRFToken']=csrf;
    const response=await fetch(url,{credentials:'same-origin',...options,headers});
    const data=await response.json().catch(()=>({error:'Máy chủ trả về dữ liệu không hợp lệ.'}));
    if(!response.ok)throw new Error(data.error||data.detail||`Yêu cầu thất bại (${response.status})`);
    return data;
  }finally{
    if(show)hideLoading();
  }
}
export async function session(){const data=await api('/api/auth/session');csrf=data.csrfToken||data.csrf_token||'';return data;}
export function array(data,key){return Array.isArray(data)?data:data[key]||data.results||[];}
export function notice(message,error=false){const el=$('notice');el.textContent=message;el.classList.toggle('error',error);el.hidden=false;clearTimeout(el.timer);el.timer=setTimeout(()=>el.hidden=true,7500);}
export function option(value,label){const el=document.createElement('option');el.value=value;el.textContent=label;return el;}
export function fillSelect(el,items,label,value){el.replaceChildren(...items.map(item=>option(value(item),label(item))));}
export function action(fn){return async event=>{try{await fn(event);}catch(error){notice(error.message,true);}};}
export function normalize(text){return String(text??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').replace(/Đ/g,'D').toLowerCase();}
export function polygons(geometry){return geometry?.type==='Polygon'?[geometry.coordinates]:geometry?.type==='MultiPolygon'?geometry.coordinates:[];}
export function featureId(f){return String(f.id??f.properties?.id??f.properties?.featureId??f.properties?.feature_id??'');}
export function featureName(f){return f.name||f.properties?.name||f.properties?.display_name||featureId(f);}
export function floorCode(f){return String(f.code??f.floor??f.floor_code??f.floorId??'');}
export function xyToWorld(point,height=0){return [point[0],height,-point[1]];}
export function routeDirection(points){for(let i=1;i<points.length;i++){const dx=points[i][0]-points[0][0],dy=points[i][1]-points[0][1];if(Math.hypot(dx,dy)>1e-8)return [dx,dy];}return [0,1];}
export function qrId(value){const raw=value.trim();try{const url=new URL(raw,location.origin);return url.searchParams.get('checkpoint')||url.searchParams.get('checkpoint_id')||url.pathname.match(/checkpoints?\/([^/]+)/)?.[1]||raw;}catch{return raw;}}
export function qrRevision(value){try{return new URL(value,location.origin).searchParams.get('revision');}catch{return null;}}
export function sortFloors(floors){const order=f=>{const c=floorCode(f);return c==='FB'?-1:c.startsWith('B')?-Number(c.slice(1)):Number(c.slice(1));};return [...floors].sort((a,b)=>order(a)-order(b));}
export function floorOrder(code){return code==='FB'?-1:code?.startsWith('B')?-Number(code.slice(1)):Number(code?.slice(1));}
export const unitPalette=['#8ecfec','#a7d78d','#f5ca78','#bcb2e5','#ee9eaa','#6fcdbf','#e7b484','#b6ccea','#e2bfe7','#d8de82','#a0e2d8','#d9b2a3'];
export function unitColors(features){const units=features.filter(f=>/unit|shop/i.test(f.properties?.role||''));const records=units.map(f=>{const rings=polygons(f.geometry).flat(),points=rings.flat();return {id:featureId(f),rings,bounds:[Math.min(...points.map(p=>p[0])),Math.min(...points.map(p=>p[1])),Math.max(...points.map(p=>p[0])),Math.max(...points.map(p=>p[1]))],adjacent:[]};});const extent=records.flatMap(r=>r.bounds);const tolerance=(extent.length?Math.max(...extent)-Math.min(...extent):1)*.008;const pointDistance=(p,a,b)=>{const dx=b[0]-a[0],dy=b[1]-a[1],s=dx*dx+dy*dy,t=s?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/s)):0;return Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy);};const close=(a,b)=>a.rings.some(ring=>ring.some(p=>b.rings.some(r=>r.some((v,k)=>k&&pointDistance(p,r[k-1],v)<=tolerance))));for(let i=0;i<records.length;i++)for(let j=i+1;j<records.length;j++){const a=records[i],b=records[j];if(a.bounds[0]>b.bounds[2]+tolerance||b.bounds[0]>a.bounds[2]+tolerance||a.bounds[1]>b.bounds[3]+tolerance||b.bounds[1]>a.bounds[3]+tolerance)continue;if(close(a,b)||close(b,a)){a.adjacent.push(b.id);b.adjacent.push(a.id);}}const colors=new Map();for(const r of records.sort((a,b)=>b.adjacent.length-a.adjacent.length||a.id.localeCompare(b.id))){const used=new Set(r.adjacent.map(id=>colors.get(id)));let color=unitPalette.find(c=>!used.has(c));for(let i=0;!color;i++){const extra=`hsl(${(i*137.5)%360} 55% 75%)`;if(!used.has(extra))color=extra;}colors.set(r.id,color);}return colors;}
export function remainingDistance(route,position){if(!position?.point)return Number(route.distance)||0;let nearest={distance:Infinity,index:0,edge:0,t:0};for(const [index,segment] of (route.segments||[]).entries()){if(segment.floor!==position.floor)continue;const points=segment.points||[];for(let edge=0;edge<Math.max(1,points.length-1);edge++){const a=points[edge],b=points[edge+1]||a;if(!a)continue;const dx=b[0]-a[0],dy=b[1]-a[1],length=dx*dx+dy*dy;const t=length?Math.max(0,Math.min(1,((position.point[0]-a[0])*dx+(position.point[1]-a[1])*dy)/length)):0;const distance=Math.hypot(position.point[0]-a[0]-t*dx,position.point[1]-a[1]-t*dy);if(distance<nearest.distance)nearest={distance,index,edge,t};}}let total=0;for(let i=nearest.index;i<(route.segments||[]).length;i++){const s=route.segments[i];for(let j=i===nearest.index?nearest.edge:0;j<(s.points||[]).length-1;j++)total+=Math.hypot(s.points[j+1][0]-s.points[j][0],s.points[j+1][1]-s.points[j][1])*(i===nearest.index&&j===nearest.edge?1-nearest.t:1);if(s.connector)total+=Number(s.connector.cost)||0;}return total;}

export function labelFits(rect, occupied, gap=4){return occupied.every(other=>rect.right+gap<=other.left||rect.left-gap>=other.right||rect.bottom+gap<=other.top||rect.top-gap>=other.bottom);}
