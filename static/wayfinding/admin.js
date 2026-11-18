import {$,api,session,array,notice,option,fillSelect,action,confirmDialog,choiceDialog,featureId,featureName,floorCode,normalize,sortFloors} from './core.js';
import {MapView} from './map.js';
import {setupAccountActions} from './auth.js';

let building=null,buildingsList=[],features=[],checkpoints=[],preview=null,versions=[],cpMapData=null,selectedDrafts=new Set(),currentQrCp=null,connectorCatalog=null;
let lastSummaryCount=0,lastPublishedCount=0,lastConnectorCount=0,activeTab='maps',loadedCpFloor=null,loadedLabelFloor=null;
const floorFeaturesCache=new Map();
const base=()=>`/api/admin/buildings/${building}`;
const previewMap=new MapView($('preview-map'));
const cpMap=new MapView($('checkpoint-map'),{onPick:point=>{$('cp-x').value=point[0].toFixed(5);$('cp-y').value=point[1].toFixed(5);cpMap.setRoute([],point);}});
cpMap.setMode('2d');

const TAB_TITLES={maps:'Bản đồ tầng & Kết nối',labels:'Tên gian hàng / POI',checkpoints:'Checkpoint & QR'};
function switchTab(tabName){
  activeTab=tabName;
  document.querySelectorAll('[data-tab]').forEach(b=>{
    const on=b.dataset.tab===tabName;
    b.classList.toggle('selected',on);
    b.setAttribute('aria-selected',String(on));
  });
  for(const tab of ['maps','labels','checkpoints'])$(`panel-${tab}`).hidden=tab!==tabName;
  if($('breadcrumb-tab'))$('breadcrumb-tab').textContent=TAB_TITLES[tabName]||tabName;
  if(tabName==='labels'&&building)action(loadLabels)();
  if(tabName==='checkpoints'&&building)action(loadCheckpoints)();
  cpMap.draw();previewMap.draw();
}

function updateDashboardKpis(){
  if($('kpi-floors'))$('kpi-floors').textContent=String(lastSummaryCount);
  if($('kpi-published'))$('kpi-published').textContent=String(lastPublishedCount);
  if($('kpi-checkpoints')){
    const activeCp=checkpoints.filter(c=>c.active).length;
    $('kpi-checkpoints').textContent=`${activeCp}/${checkpoints.length}`;
  }
  if($('kpi-connectors'))$('kpi-connectors').textContent=String(lastConnectorCount);
}

async function getFloorFeatures(floor,force=false){
  if(!floor)return null;
  if(!force&&floorFeaturesCache.has(floor))return floorFeaturesCache.get(floor);
  const data=await api(`${base()}/features?floor=${encodeURIComponent(floor)}`);
  floorFeaturesCache.set(floor,data);
  return data;
}

function report(el,data){el.textContent=typeof data==='string'?data:JSON.stringify(data,null,2);}
function getFeatures(data){return Array.isArray(data)?data:data.features?.features||data.features||[];}
function updateBatchButton(){const count=selectedDrafts.size;$('publish-selected').disabled=count===0;$('publish-selected').textContent=count?`Publish ${count} bản đã chọn`:'Publish các bản đã chọn';}
function updateOwnerButton(){const current=buildingsList.find(b=>String(b.id)===String(building));$('manage-building-admins').hidden=!current?.is_owner;}

async function loadBuildings(){
  const result=await api('/api/admin/buildings');
  buildingsList=array(result,'buildings');
  fillSelect($('admin-building'),buildingsList,b=>b.name,b=>b.id);
  if(buildingsList.length){
    if(!buildingsList.some(b=>String(b.id)===String(building)))building=String(buildingsList[0].id);
    $('admin-building').value=building;
    updateOwnerButton();
    await loadBuilding();
  }else{
    $('manage-building-admins').hidden=true;
    lastSummaryCount=0;lastPublishedCount=0;lastConnectorCount=0;checkpoints=[];
    updateDashboardKpis();
    $('floor-summary').textContent='Tạo tòa nhà, sau đó nhập bản đồ tầng.';
  }
}

async function loadBuilding(){
  floorFeaturesCache.clear();loadedCpFloor=null;loadedLabelFloor=null;
  const [result,cpRes]=await Promise.all([api(`${base()}/floors`),api(`${base()}/checkpoints`)]);
  checkpoints=array(cpRes,'checkpoints');
  const floors=sortFloors(array(result,'floors'));
  for(const id of ['label-floor','cp-floor'])fillSelect($(id),floors,f=>`${floorCode(f)}${f.status?' · '+f.status:''}`,floorCode);
  const summary=result.summary||result;
  lastSummaryCount=summary.count??summary.floor_count??floors.length;
  lastPublishedCount=floors.filter(f=>Boolean(f.published)).length;
  updateDashboardKpis();

  $('floor-summary').textContent=`${lastSummaryCount} tầng thực có dữ liệu · Cao nhất: ${summary.highest_floor??summary.highest_above_ground??summary.highest??'—'}${(summary.missing_floors||summary.missing||[]).length?' · Còn thiếu: '+(summary.missing_floors||summary.missing).join(', '):''}`;
  versions=result.versions||floors.flatMap(f=>(f.versions||[]).map(v=>({...v,floor:v.floor||floorCode(f)})));
  selectedDrafts.clear();updateBatchButton();
  $('versions').replaceChildren();

  for(const floor of floors){
    const isPublished=Boolean(floor.published);
    const line=document.createElement('div');line.className=`version-floor ${isPublished?'is-published':'is-draft'}`;
    const titleRow=document.createElement('div');titleRow.className='version-floor-head';
    const title=document.createElement('h3');title.textContent=`Tầng ${floorCode(floor)}`;
    const badge=document.createElement('span');badge.className=`floor-badge ${isPublished?'is-published':'is-draft'}`;badge.textContent=floor.status||(isPublished?'Published':'Draft');
    titleRow.append(title,badge);line.append(titleRow);

    const matching=versions.filter(v=>(v.floor||v.floor_code)===floorCode(floor));
    for(const v of matching){
      const status=v.status||(floor.published===v.id?'published':'draft');
      const hasErr=(v.validation?.errors||[]).length>0;
      const item=document.createElement('div');item.className='version-item';
      if(status==='draft'&&!hasErr){
        const cb=document.createElement('input');cb.type='checkbox';cb.className='draft-check';cb.dataset.vid=String(v.id);cb.title='Chọn để publish hàng loạt';
        cb.addEventListener('change',()=>{if(cb.checked)selectedDrafts.add(v.id);else selectedDrafts.delete(v.id);updateBatchButton();});
        item.append(cb);
      }
      const button=document.createElement('button');button.type='button';button.className=`version-button is-${status}`;
      button.textContent=`${v.filename||v.source_filename||'Phiên bản '+v.id} · ${status}${hasErr?' (Lỗi)':''} #${v.id}`;
      button.addEventListener('click',action(()=>openVersion(v.id)));
      item.append(button);
      if(status==='draft'){
        const del=document.createElement('button');del.type='button';del.className='small-button version-del';del.textContent='Xóa';
        del.addEventListener('click',action(async()=>{
          const ok=await confirmDialog({title:'Xóa bản Draft',message:`Bạn chắc chắn muốn xóa bản Draft #${v.id} của tầng ${floorCode(floor)}?`,confirmText:'Xóa bản Draft',danger:true});
          if(!ok)return;
          await api(`/api/admin/versions/${v.id}`,{method:'DELETE'});
          if(preview?.id===v.id){$('preview-section').hidden=true;preview=null;}
          notice(`Đã xóa bản Draft #${v.id}.`);
          await loadBuilding();
        }));
        item.append(del);
      }
      line.append(item);
    }
    $('versions').append(line);
  }
  await loadConnectors();
  if(activeTab==='labels')await loadLabels();
  if(activeTab==='checkpoints')await loadCheckpoints();
}

async function openVersion(id){
  preview=await api(`/api/admin/versions/${id}`);
  preview.id=preview.id||id;
  $('preview-section').hidden=false;
  report($('version-report'),{floor:preview.floor||preview.floor_code,status:preview.status,validation:preview.validation,diff:preview.diff,checkpoints:preview.checkpoints_needing_review||preview.checkpoint_conflicts||preview.diff?.checkpoint_conflicts,label_conflicts:preview.label_conflicts||preview.diff?.label_conflicts});
  const data=preview.map||preview;
  previewMap.setData(data,preview.floor||preview.floor_code);
  const errors=preview.validation?.errors||[];
  $('publish-version').disabled=errors.length>0||preview.status==='published';
  $('rollback-version').disabled=preview.status==='draft';
  $('preview-section').scrollIntoView({behavior:'smooth',block:'start'});
}

async function versionMutation(kind){
  if(!preview)return;
  const floorLabel=preview.floor||preview.floor_code;
  const ok=await confirmDialog({
    title:kind==='publish'?`Phát hành tầng ${floorLabel}`:`Rollback tầng ${floorLabel}`,
    message:`${kind==='publish'?'Phát hành':'Khôi phục'} bản đồ tầng ${floorLabel}? Checkpoint và các tuyến liên quan sẽ được kiểm tra lại tự động.`,
    confirmText:kind==='publish'?'Publish tầng này':'Rollback về bản này',
  });
  if(!ok)return;
  const label_decisions={};
  for(const id of preview.diff?.label_conflicts||[]){
    const choice=await choiceDialog({
      title:`Xung đột nhãn: ${id}`,
      message:`Nhãn "${id}" vừa thay đổi ở bản đồ mới. Bạn muốn giữ tên đã chỉnh sửa trước đó hay nhận tên mới từ nguồn?`,
      options:[{label:'Hủy',value:null,cls:'small-button'},{label:'Nhận tên nguồn',value:'source',cls:'small-button'},{label:'Giữ tên đã sửa',value:'keep',cls:'primary'}],
      defaultValue:null,
    });
    if(!['keep','source'].includes(choice))return;
    label_decisions[id]=choice;
  }
  const result=await api(`/api/admin/versions/${preview.id}/${kind}`,{method:'POST',body:JSON.stringify({label_decisions})});
  notice(kind==='publish'?'Đã phát hành tầng.':'Đã rollback tầng.');
  await loadBuilding();
  await openVersion(result.version_id||preview.id);
}

$('publish-version').addEventListener('click',action(()=>versionMutation('publish')));
$('rollback-version').addEventListener('click',action(()=>versionMutation('rollback')));
$('preview-after').addEventListener('click',()=>preview&&previewMap.setData(preview.map||preview,preview.floor||preview.floor_code));
$('preview-before').addEventListener('click',()=>{if(preview?.previous||preview?.before)previewMap.setData(preview.previous||preview.before,preview.floor||preview.floor_code);else notice('Phiên bản này chưa có hình học trước đó để đối chiếu.');});

$('import-form').addEventListener('submit',action(async e=>{
  e.preventDefault();
  if(!building)throw new Error('Tạo hoặc chọn tòa nhà trước khi tải bản đồ.');
  const files=[...$('map-files').files];
  const pattern=/^floor_map_(FB|F(?:0|[1-9][0-9]*)|B[1-9][0-9]*)\.(gpkg|geojson)$/;
  const seen=new Set();
  for(const file of files){
    const match=file.name.match(pattern);
    if(!match)throw new Error(`Tên tệp không hợp lệ: ${file.name}. Dùng floor_map_F1.gpkg hoặc .geojson.`);
    if(seen.has(match[1]))throw new Error(`Trùng tầng ${match[1]} trong cùng đợt tải.`);
    seen.add(match[1]);
  }
  const form=new FormData();
  files.forEach(f=>form.append('files',f));
  if($('mapping').value.trim()){JSON.parse($('mapping').value);form.append('mapping',$('mapping').value);}
  $('upload-status').hidden=false;$('upload-status').textContent='Đang nhập và kiểm tra. Bản đang phát hành tiếp tục hoạt động.';
  try{
    const data=await api(`${base()}/imports`,{method:'POST',body:form,loadingText:'Đang tải lên và kiểm tra bản đồ GIS…'});
    $('upload-status').textContent='Kiểm tra hoàn tất. Mỗi tệp hợp lệ tạo draft, chưa tự phát hành.';
    const pre=document.createElement('pre');pre.className='report';report(pre,data);
    const link=document.createElement('a');link.className='small-button';link.textContent='Tải báo cáo validation';link.download='validation-report.json';link.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
    $('import-report').replaceChildren(pre,link);
    await loadBuilding();
  }catch(error){
    $('upload-status').textContent='Nhập thất bại. Bản đang phát hành không thay đổi.';
    throw error;
  }
}));

async function loadLabels(force=false){
  const floor=$('label-floor').value;
  if(!floor){$('label-list').textContent='Chưa có tầng để sửa nhãn.';return;}
  if(!force&&loadedLabelFloor===floor&&features.length)return;
  const data=await getFloorFeatures(floor,force);
  loadedLabelFloor=floor;
  features=getFeatures(data).filter(f=>/^(unit|poi)$/.test(f.properties?.role||f.role||''));
  renderLabels();
}

function renderLabels(){
  const q=normalize($('label-search').value);
  $('label-list').replaceChildren();
  for(const f of features.filter(f=>normalize(featureName(f)+' '+featureId(f)).includes(q))){
    const row=document.createElement('form');row.className='label-row';
    const info=document.createElement('div');
    const title=document.createElement('strong');title.textContent=featureId(f);
    const source=document.createElement('span');source.textContent=`Tên nguồn: ${f.properties?.source_name||f.source_name||f.properties?.name||f.name||'—'}`;
    info.append(title,source);
    const input=document.createElement('input');input.value=featureName(f);input.required=true;input.maxLength=200;input.setAttribute('aria-label',`Tên hiển thị ${featureId(f)}`);
    const save=document.createElement('button');save.className='small-button';save.textContent='Lưu tên';
    const restore=document.createElement('button');restore.type='button';restore.className='text-button';restore.textContent='Khôi phục tên nguồn';
    restore.addEventListener('click',action(async()=>{
      await api(`${base()}/labels/${encodeURIComponent(featureId(f))}?floor=${encodeURIComponent($('label-floor').value)}`,{method:'DELETE'});
      const orig=f.properties?.source_name||f.source_name||featureId(f);
      if(f.properties)f.properties.name=orig; else f.name=orig;
      input.value=orig;
      notice('Đã khôi phục tên nguồn.');
    }));
    row.append(info,input,save,restore);
    row.addEventListener('submit',action(async e=>{
      e.preventDefault();
      await api(`${base()}/labels/${encodeURIComponent(featureId(f))}`,{method:'PATCH',body:JSON.stringify({floor:$('label-floor').value,name:input.value})});
      if(f.properties)f.properties.name=input.value; else f.name=input.value;
      notice('Đã cập nhật tên hiển thị; hình học không đổi.');
    }));
    $('label-list').append(row);
  }
  if(!$('label-list').children.length)$('label-list').textContent='Không tìm thấy địa điểm phù hợp.';
}

async function loadCheckpoints(){
  const floor=$('cp-floor').value;
  if(!floor){checkpoints=[];updateDashboardKpis();return;}
  if(loadedCpFloor!==floor){
    const map=await getFloorFeatures(floor);
    cpMapData={...map,features:getFeatures(map)};
    cpMap.setData(cpMapData,floor);
    fillSelect($('cp-feature'),getFeatures(map),f=>`${featureName(f)} (${featureId(f)})`,featureId);
    $('cp-feature').prepend(option('','Không gắn mốc'));
    $('cp-feature').value='';
    loadedCpFloor=floor;
  }
  renderCheckpoints();
}

function clearCheckpoint(){$('cp-form').reset();$('cp-id').value='';$('cp-form-title').textContent='Thêm checkpoint';cpMap.setRoute([],null);}
function editCheckpoint(cp){$('cp-id').value=cp.id;$('cp-name').value=cp.name;$('cp-x').value=cp.x;$('cp-y').value=cp.y;$('cp-feature').value=cp.feature_id||'';$('cp-active').checked=cp.active;$('cp-form-title').textContent=`Sửa checkpoint: ${cp.name}`;cpMap.setRoute([],[cp.x,cp.y]);$('cp-form').scrollIntoView({block:'nearest'});}
function openQrModal(cp){currentQrCp=cp;$('qr-title').textContent=cp.name;$('qr-meta').textContent=`Tầng ${cp.floor||cp.floor_code} · ID #${cp.id} · Revision ${cp.revision??1} · (${Number(cp.x).toFixed(2)}, ${Number(cp.y).toFixed(2)})`;const src=`/api/admin/checkpoints/${cp.id}/qr?rev=${cp.revision??1}`;$('qr-image').src=src;$('qr-download').href=`/api/admin/checkpoints/${cp.id}/qr`;$('qr-download').download=`checkpoint-${cp.floor||cp.floor_code}-${cp.id}.svg`;$('qr-dialog').showModal();}

function renderCheckpoints(){
  const floor=$('cp-floor').value;
  const floorCps=checkpoints.filter(c=>(c.floor||c.floor_code)===floor);
  const activeCount=floorCps.filter(c=>c.active).length;
  $('cp-stats').textContent=`${floorCps.length} điểm · ${activeCount} Active · ${floorCps.length-activeCount} Inactive`;
  const q=normalize($('cp-search').value);
  const filter=$('cp-filter').value;
  const list=floorCps.filter(cp=>{
    if(filter==='active'&&!cp.active)return false;
    if(filter==='inactive'&&cp.active)return false;
    if(q&&!normalize(`${cp.name} ${cp.id} ${cp.feature_id||''}`).includes(q))return false;
    return true;
  });
  $('cp-list').replaceChildren();
  for(const cp of list){
    const card=document.createElement('div');card.className='cp-card';
    const head=document.createElement('div');head.className='cp-card-head';
    const title=document.createElement('strong');title.textContent=cp.name;
    const badge=document.createElement('span');badge.className=`cp-badge ${cp.active?'is-active':'is-inactive'}`;badge.textContent=cp.active?'Active QR':'Inactive';
    head.append(title,badge);
    const detail=document.createElement('p');detail.className='hint';detail.textContent=`ID #${cp.id} · (${Number(cp.x).toFixed(2)}, ${Number(cp.y).toFixed(2)})${cp.feature_id?' · '+cp.feature_id:''} · ${cp.verified?'Verified':'UNVERIFIED'}`;
    const btns=document.createElement('div');btns.className='cp-card-actions';
    for(const [label,fn] of [
      ['Vị trí / Sửa',()=>editCheckpoint(cp)],
      [cp.active?'Tắt QR':'Bật QR',async()=>{
        const updated=await api(`/api/admin/checkpoints/${cp.id}`,{method:'PATCH',body:JSON.stringify({active:!cp.active})});
        checkpoints=checkpoints.map(x=>x.id===cp.id?updated:x);
        updateDashboardKpis();renderCheckpoints();
      }],
      ['Xem QR',()=>{if(!cp.active)throw new Error('Hãy bật Active QR cho checkpoint trước khi xem mã QR.');openQrModal(cp);}],
      ['Xóa',async()=>{
        const ok=await confirmDialog({title:'Xóa checkpoint',message:`Xóa checkpoint "${cp.name}"? Mã QR hiện tại sẽ không còn hiệu lực.`,confirmText:'Xóa checkpoint',danger:true});
        if(!ok)return;
        await api(`/api/admin/checkpoints/${cp.id}`,{method:'DELETE'});
        checkpoints=checkpoints.filter(x=>x.id!==cp.id);
        clearCheckpoint();updateDashboardKpis();renderCheckpoints();
      }]
    ]){
      const button=document.createElement('button');button.type='button';button.className='small-button';button.textContent=label;
      button.addEventListener('click',action(fn));btns.append(button);
    }
    card.append(head,detail,btns);$('cp-list').append(card);
  }
  if(!list.length)$('cp-list').textContent=floorCps.length?'Không tìm thấy checkpoint khớp bộ lọc.':'Chưa có checkpoint ở tầng này. Chọn điểm trên hành lang hoặc Import JSON để thêm.';
}

$('cp-form').addEventListener('submit',action(async e=>{
  e.preventDefault();
  const data={floor:$('cp-floor').value,name:$('cp-name').value,x:Number($('cp-x').value),y:Number($('cp-y').value),feature_id:$('cp-feature').value||'',active:$('cp-active').checked,verified:false};
  const ok=await confirmDialog({
    title:'Lưu checkpoint',
    message:`Lưu checkpoint "${data.name}" tại (${data.x}, ${data.y}) trên tầng ${data.floor}${data.active?' và kích hoạt QR':''}?`,
    confirmText:'Xác nhận & lưu',
  });
  if(!ok)return;
  const id=$('cp-id').value;
  const saved=await api(id?`/api/admin/checkpoints/${id}`:`${base()}/checkpoints`,{method:id?'PATCH':'POST',body:JSON.stringify(data)});
  checkpoints=id?checkpoints.map(x=>x.id===saved.id?saved:x):[...checkpoints,saved];
  notice('Đã lưu checkpoint và cập nhật điểm neo.');
  clearCheckpoint();updateDashboardKpis();renderCheckpoints();
}));

$('cp-new').addEventListener('click',clearCheckpoint);
$('cp-floor').addEventListener('change',action(async()=>{clearCheckpoint();await loadCheckpoints();}));
$('label-floor').addEventListener('change',action(()=>loadLabels()));
$('label-search').addEventListener('input',renderLabels);
$('admin-building').addEventListener('change',action(async e=>{building=e.target.value;updateOwnerButton();clearCheckpoint();await loadBuilding();}));

$('new-building').addEventListener('click',()=>{$('building-form').reset();$('building-dialog').showModal();$('building-name-input').focus();});
$('close-building').addEventListener('click',()=>$('building-dialog').close());
$('building-form').addEventListener('submit',action(async e=>{
  e.preventDefault();
  const name=$('building-name-input').value.trim();if(!name)return;
  const data=await api('/api/admin/buildings',{method:'POST',body:JSON.stringify({name})});
  building=String(data.id||data.building?.id);
  $('building-dialog').close();notice(`Đã tạo tòa nhà "${name}".`);
  await loadBuildings();
}));

async function loadBuildingAdmins(){
  const res=await api(`${base()}/admins`);
  const list=$('building-admins-list');list.replaceChildren();
  for(const u of (res.admins||[])){
    const row=document.createElement('div');row.className='member-row';
    const info=document.createElement('div');
    const uname=document.createElement('strong');uname.textContent=u.username;
    const uemail=document.createElement('span');uemail.textContent=u.email||'';
    info.append(uname,uemail);row.append(info);
    if(u.is_owner){
      const badge=document.createElement('span');badge.className='floor-badge is-published';badge.textContent='Chủ tòa nhà';row.append(badge);
    }else{
      const rm=document.createElement('button');rm.type='button';rm.className='small-button version-del';rm.textContent='Gỡ quyền';
      rm.addEventListener('click',action(async()=>{
        const ok=await confirmDialog({title:'Gỡ quyền Admin',message:`Gỡ quyền quản lý của "${u.username}" khỏi tòa nhà này?`,confirmText:'Gỡ quyền',danger:true});
        if(!ok)return;
        await api(`${base()}/admins/${u.id}`,{method:'DELETE'});
        notice(`Đã gỡ ${u.username}.`);await loadBuildingAdmins();
      }));
      row.append(rm);
    }
    list.append(row);
  }
}

$('manage-building-admins').addEventListener('click',action(async()=>{
  const cur=buildingsList.find(b=>String(b.id)===String(building));
  $('building-admins-title').textContent=`Admin tòa nhà: ${cur?.name||''}`;
  await loadBuildingAdmins();
  $('building-admins-dialog').showModal();
}));
$('close-building-admins').addEventListener('click',()=>$('building-admins-dialog').close());
$('add-building-admin-form').addEventListener('submit',action(async e=>{
  e.preventDefault();
  const identifier=$('add-admin-ident').value.trim();if(!identifier)return;
  await api(`${base()}/admins`,{method:'POST',body:JSON.stringify({identifier})});
  $('add-building-admin-form').reset();notice('Đã thêm Admin vào tòa nhà.');
  await loadBuildingAdmins();
}));

document.querySelectorAll('[data-tab]').forEach(button=>button.addEventListener('click',()=>switchTab(button.dataset.tab)));
document.querySelectorAll('[data-jump-tab]').forEach(button=>button.addEventListener('click',()=>switchTab(button.dataset.jumpTab)));
$('kpi-open-connectors')?.addEventListener('click',()=>{
  switchTab('maps');
  if($('connector-details'))$('connector-details').open=true;
  $('connector-box')?.scrollIntoView({behavior:'smooth',block:'start'});
});
$('sidebar-toggle')?.addEventListener('click',()=>$('dash-shell')?.classList.toggle('sidebar-collapsed'));

async function loadConnectors(){
  const catalog=await api(`${base()}/connectors/catalog`);
  const list=catalog.existing||[];
  lastConnectorCount=list.length;
  updateDashboardKpis();
  $('connector-mapping').value=JSON.stringify(list,null,2);
  connectorCatalog=catalog;
  renderConnectorBuilder(catalog,list);
}

function renderConnectorBuilder(catalog,existing){
  const floors=catalog.floors||[];
  const floorIdx=Object.fromEntries(floors.map((c,i)=>[c,i]));
  const elevBox=$('elevator-builder');elevBox.replaceChildren();
  for(const elev of (catalog.elevators||[])){
    const links=existing.filter(l=>l.connector_id===elev.connector_id&&l.type==='elevator');
    const activeFloors=new Set(links.flatMap(l=>[l.from?.floor,l.to?.floor]).filter(Boolean));
    const enabled=links.length>0;
    let baseCost=2,perFloorCost=0.5;
    if(links.length){
      const d1=links.find(l=>Math.abs((floorIdx[l.to?.floor]??0)-(floorIdx[l.from?.floor]??0))===1);
      const d2=links.find(l=>Math.abs((floorIdx[l.to?.floor]??0)-(floorIdx[l.from?.floor]??0))===2);
      if(d1&&d2){perFloorCost=Math.max(0,Number(d2.cost)-Number(d1.cost));baseCost=Math.max(0.1,Number(d1.cost)-perFloorCost);}
      else if(d1){baseCost=Number(d1.cost);perFloorCost=0;}
    }
    const card=document.createElement('div');card.className='conn-card';card.dataset.elev=elev.connector_id;
    const head=document.createElement('div');head.className='conn-card-head';
    const title=document.createElement('strong');title.textContent=`${elev.name} (${elev.connector_id})`;
    const toggle=document.createElement('label');toggle.className='conn-toggle';
    const cb=document.createElement('input');cb.type='checkbox';cb.className='elev-enabled';cb.checked=enabled;
    toggle.append(cb,document.createTextNode(' Hoạt động'));
    head.append(title,toggle);
    const params=document.createElement('div');params.className='conn-params';
    const l1=document.createElement('label');l1.textContent='Base Cost';
    const i1=document.createElement('input');i1.type='number';i1.step='0.1';i1.min='0.1';i1.className='elev-base';i1.value=String(Number(baseCost.toFixed(2)));l1.append(i1);
    const l2=document.createElement('label');l2.textContent='Per-Floor Cost';
    const i2=document.createElement('input');i2.type='number';i2.step='0.1';i2.min='0';i2.className='elev-step';i2.value=String(Number(perFloorCost.toFixed(2)));l2.append(i2);
    params.append(l1,l2);
    const stops=document.createElement('div');stops.className='stop-chips';
    for(const st of elev.stops){
      const chip=document.createElement('label');chip.className='stop-chip';
      const scb=document.createElement('input');scb.type='checkbox';scb.className='elev-stop';scb.value=st.floor;
      scb.checked=enabled?activeFloors.has(st.floor):true;
      chip.append(scb,document.createTextNode(st.floor));
      stops.append(chip);
    }
    card.append(head,params,stops);elevBox.append(card);
  }
  if(!elevBox.children.length)elevBox.textContent='Chưa có trục thang máy nào đủ điều kiện trên các tầng đã publish.';

  const pairBox=$('pair-builder');pairBox.replaceChildren();
  for(const pair of (catalog.pairs||[])){
    if(!pair.connectors.length)continue;
    const group=document.createElement('div');group.className='conn-pair';
    const h=document.createElement('h4');h.textContent=`${pair.from_floor} ↔ ${pair.to_floor}`;group.append(h);
    for(const item of pair.connectors){
      const match=existing.find(l=>l.connector_id===item.connector_id&&((l.from?.floor===pair.from_floor&&l.to?.floor===pair.to_floor)||(l.from?.floor===pair.to_floor&&l.to?.floor===pair.from_floor)));
      let dir='both';
      if(match&&match.direction==='from_to')dir=match.from?.floor===pair.from_floor?'up':'down';
      const row=document.createElement('div');row.className='conn-row';
      row.dataset.cid=item.connector_id;row.dataset.from=pair.from_floor;row.dataset.to=pair.to_floor;
      const toggle=document.createElement('label');toggle.className='conn-toggle';
      const cb=document.createElement('input');cb.type='checkbox';cb.className='pair-enabled';cb.checked=Boolean(match);
      const kind=item.type==='escalator'?'Thang cuốn':'Thang bộ';
      toggle.append(cb,document.createTextNode(` ${item.name} (${kind})`));
      const dirSel=document.createElement('select');dirSel.className='pair-dir';
      for(const [val,txt] of [['both','2 chiều (↔)'],['up',`Chỉ lên (${pair.from_floor} → ${pair.to_floor})`],['down',`Chỉ xuống (${pair.to_floor} → ${pair.from_floor})`]])dirSel.append(option(val,txt));
      dirSel.value=dir;
      const costIn=document.createElement('input');costIn.type='number';costIn.step='0.1';costIn.min='0.1';costIn.className='pair-cost';
      costIn.value=String(match?Number(match.cost):(item.type==='escalator'?2:5));
      costIn.title='Chi phí (Cost)';
      row.append(toggle,dirSel,costIn);group.append(row);
    }
    pairBox.append(group);
  }
  if(!pairBox.children.length)pairBox.textContent='Cần ít nhất 2 tầng liền kề đã publish để cấu hình thang cuốn / thang bộ.';
}

$('save-visual-connectors').addEventListener('click',action(async()=>{
  if(!connectorCatalog)return;
  const floors=connectorCatalog.floors||[];
  const floorIdx=Object.fromEntries(floors.map((c,i)=>[c,i]));
  const links=[];
  for(const card of document.querySelectorAll('#elevator-builder .conn-card')){
    if(!card.querySelector('.elev-enabled').checked)continue;
    const cid=card.dataset.elev;
    const elev=connectorCatalog.elevators.find(e=>e.connector_id===cid);
    const baseCost=Number(card.querySelector('.elev-base').value);
    const stepCost=Number(card.querySelector('.elev-step').value);
    if(!Number.isFinite(baseCost)||baseCost<=0||!Number.isFinite(stepCost)||stepCost<0)throw new Error(`Cost của ${cid} không hợp lệ.`);
    const chosen=new Set([...card.querySelectorAll('.elev-stop:checked')].map(el=>el.value));
    const stops=elev.stops.filter(s=>chosen.has(s.floor));
    if(stops.length<2)throw new Error(`Thang máy ${cid} cần chọn ít nhất 2 tầng dừng.`);
    for(let i=0;i<stops.length;i++){
      for(let j=i+1;j<stops.length;j++){
        const a=stops[i],b=stops[j];
        const diff=Math.abs((floorIdx[b.floor]??j)-(floorIdx[a.floor]??i));
        const cost=Math.max(0.1,Number((baseCost+diff*stepCost).toFixed(2)));
        links.push({connector_id:cid,type:'elevator',direction:'both',cost,verified:false,evidence:`Visual Builder ${a.floor}/${b.floor} ${cid}`,from:{floor:a.floor,feature_id:a.feature_id,point:a.point},to:{floor:b.floor,feature_id:b.feature_id,point:b.point}});
      }
    }
  }
  for(const row of document.querySelectorAll('#pair-builder .conn-row')){
    if(!row.querySelector('.pair-enabled').checked)continue;
    const cid=row.dataset.cid,fromFloor=row.dataset.from,toFloor=row.dataset.to;
    const pair=connectorCatalog.pairs.find(p=>p.from_floor===fromFloor&&p.to_floor===toFloor);
    const item=pair?.connectors.find(c=>c.connector_id===cid);
    if(!item)continue;
    const dir=row.querySelector('.pair-dir').value;
    const cost=Number(row.querySelector('.pair-cost').value);
    if(!Number.isFinite(cost)||cost<=0)throw new Error(`Cost của ${cid} (${fromFloor}↔${toFloor}) phải > 0.`);
    const fromEnd=dir==='down'?item.to:item.from;
    const toEnd=dir==='down'?item.from:item.to;
    links.push({connector_id:cid,type:item.type,direction:dir==='both'?'both':'from_to',cost,verified:false,evidence:`Visual Builder ${fromEnd.floor}/${toEnd.floor} ${cid}`,from:fromEnd,to:toEnd});
  }
  await api(`${base()}/connectors`,{method:'PATCH',body:JSON.stringify({connectors:links})});
  $('connector-mapping').value=JSON.stringify(links,null,2);
  lastConnectorCount=links.length;updateDashboardKpis();
  notice(`Đã lưu ${links.length} kết nối liên tầng. Tuyến đường mới sẽ tự áp dụng cấu hình này.`);
}));

$('connector-form').addEventListener('submit',action(async e=>{
  e.preventDefault();
  const connectors=JSON.parse($('connector-mapping').value);
  await api(`${base()}/connectors`,{method:'PATCH',body:JSON.stringify({connectors})});
  lastConnectorCount=connectors.length;updateDashboardKpis();
  notice('Đã kiểm tra và lưu bảng kết nối. Tuyến liên quan cần tính lại.');
}));

$('suggest-connectors').addEventListener('click',action(async()=>{
  const res=await api(`${base()}/connectors/suggest`);
  const suggested=res.suggested||[];
  if(!suggested.length){notice('Không tìm thấy thêm kết nối mới nào giữa các tầng đã publish.');return;}
  let current=[];
  try{current=JSON.parse($('connector-mapping').value||'[]');}catch{current=res.existing||[];}
  const merged=[...(Array.isArray(current)?current:[]),...suggested];
  $('connector-mapping').value=JSON.stringify(merged,null,2);
  notice(`Đã gợi ý thêm ${suggested.length} kết nối mới. Hãy kiểm tra rồi bấm "Kiểm tra & lưu JSON".`);
}));

$('select-all-drafts').addEventListener('click',()=>{
  const boxes=[...document.querySelectorAll('.draft-check')];
  const allChecked=boxes.length>0&&boxes.every(b=>b.checked);
  selectedDrafts.clear();
  for(const b of boxes){b.checked=!allChecked;if(b.checked)selectedDrafts.add(Number(b.dataset.vid));}
  updateBatchButton();
});

$('publish-selected').addEventListener('click',action(async()=>{
  const ids=[...selectedDrafts];if(!ids.length)return;
  const ok=await confirmDialog({title:'Publish hàng loạt',message:`Bạn chắc chắn muốn publish ${ids.length} phiên bản Draft đã chọn lên bản chính thức?`,confirmText:`Publish ${ids.length} tầng`});
  if(!ok)return;
  const res=await api(`${base()}/publish-batch`,{method:'POST',body:JSON.stringify({version_ids:ids}),loadingText:'Đang phát hành các tầng đã chọn…'});
  notice(`Đã publish ${(res.published||[]).length} tầng: ${(res.published||[]).join(', ')}.`);
  await loadBuilding();
}));

$('cp-search').addEventListener('input',renderCheckpoints);
$('cp-filter').addEventListener('change',renderCheckpoints);
$('close-qr').addEventListener('click',()=>$('qr-dialog').close());
$('qr-copy').addEventListener('click',action(async()=>{
  if(!currentQrCp)return;
  const url=`${location.origin}/?checkpoint=${currentQrCp.id}&revision=${currentQrCp.revision??1}`;
  await navigator.clipboard.writeText(url);
  notice('Đã copy link điểm xuất phát QR.');
}));
$('cp-import-file').addEventListener('change',async e=>{const file=e.target.files?.[0];if(!file)return;$('cp-import-json').value=await file.text();});
$('cp-import-form').addEventListener('submit',action(async e=>{
  e.preventDefault();
  const raw=$('cp-import-json').value.trim();if(!raw)throw new Error('Hãy chọn tệp .json hoặc dán nội dung JSON.');
  const parsed=JSON.parse(raw);
  const activate=$('cp-import-activate').checked;
  const res=await api(`${base()}/checkpoints/import`,{method:'POST',body:JSON.stringify({data:parsed,activate_all:activate}),loadingText:'Đang kiểm tra và nhập Checkpoint…'});
  if(Array.isArray(res.created)&&res.created.length)checkpoints=[...checkpoints,...res.created];
  $('cp-import-report').hidden=false;
  report($('cp-import-report'),{total_created:res.total_created,total_skipped:res.total_skipped,skipped:res.skipped});
  notice(`Import hoàn tất: tạo ${res.total_created} checkpoint, bỏ qua ${res.total_skipped}.`);
  updateDashboardKpis();renderCheckpoints();
}));

await action(async()=>{
  const user=await session();
  if(user.role!=='ADMIN'){location.href='/login';return;}
  if($('nav-username'))$('nav-username').textContent=user.username||'Admin';
  setupAccountActions();
  await loadBuildings();
})();
