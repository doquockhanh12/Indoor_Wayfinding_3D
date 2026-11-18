import copy, hashlib, json, math, tempfile, unicodedata
from pathlib import Path
from functools import wraps
from django.db import transaction
from django.db.models import Prefetch
from django.http import HttpResponse
from django.views.decorators.http import require_http_methods
from accounts.views import guard, body, response, error
from .gis.rendering import render_triangles
from .models import Building, Floor, SourceAsset, MapVersion, FeatureLabelOverride, Checkpoint, CheckpointRevision, AuditLog, ImportJob, RouteSession
from .gis import parse_floor_filename, floor_summary, import_floor, validate_point, build_graph, route_floor, target_access_point, route_building, connector_links, route_steps, access_point_info

def public(fn):
    @wraps(fn)
    def inner(request,*args,**kwargs):
        if request.user.is_authenticated and (request.user.role!='ADMIN' or request.user.is_superuser or request.user.is_staff): return error('Forbidden',403)
        try: return fn(request,*args,**kwargs)
        except ValueError as e: return error(e)
    return inner

def building(request,bid):
    b=Building.objects.filter(pk=bid,admins=request.user).first()
    if not b: raise ValueError('Building not found or access denied')
    return b

def floor(b,code):
    f=Floor.objects.filter(building=b,code=code).select_related('published').defer('published__graph').first()
    if not f: raise ValueError('Floor not found')
    return f

def version_status(f,v,archived_ids=None):
    if f.published_id==v.id: return 'published'
    if archived_ids is not None:
        return 'archived' if v.id in archived_ids else 'draft'
    history=AuditLog.objects.filter(building=f.building,action='publish')
    if history.filter(details__new=v.id).exists() or history.filter(details__old=v.id).exists(): return 'archived'
    return 'draft'

def info(f,archived_ids=None,prefetched_versions=None):
    vs=prefetched_versions if prefetched_versions is not None else list(f.versions.select_related('source').defer('features','graph').order_by('-id'))
    return {'code':f.code,'floor':f.code,'published':f.published_id,'status':'Published' if f.published_id else 'Draft','versions':[{'id':v.id,'status':version_status(f,v,archived_ids),'filename':v.source.filename,'created_at':v.created_at.isoformat(),'validation':v.validation,'source_hash':v.source.sha256} for v in vs]}

def serialize_cp(c):
    return {'id':c.id,'building_id':c.floor.building_id,'floor':c.floor.code,'name':c.name,'x':c.x,'y':c.y,'feature_id':c.feature_id,'active':c.active,'verified':c.verified,'revision':c.revision}

def decorated_features(f,v=None):
    v=v or f.published
    if not v: return []
    features=copy.deepcopy(v.features); labels=dict(FeatureLabelOverride.objects.filter(floor=f).values_list('feature_id','name'))
    for item in features:
        props=item.setdefault('properties',{}); key=str(item.get('id',props.get('featureId',props.get('id',''))))
        props['source_name']=props.get('name','')
        item['render_triangles']=render_triangles(item['geometry'])
        if key in labels: props['name']=labels[key]
    return features

def audit(request,b,action,details): AuditLog.objects.create(actor=request.user,building=b,action=action,details=details)
def cp_revision(request,c): CheckpointRevision.objects.create(checkpoint=c,actor=request.user,snapshot=serialize_cp(c))

@guard('ADMIN')
def buildings(request):
    if request.method=='GET':
        items=[]
        for b in Building.objects.filter(admins=request.user).order_by('id'):
            owner_id=b.owner_id or b.admins.order_by('id').values_list('id',flat=True).first()
            items.append({'id':b.id,'name':b.name,'is_owner':owner_id==request.user.id})
        return response({'buildings':items})
    if request.method!='POST': return error('Method not allowed',405)
    name=str(body(request).get('name','')).strip()
    if not name or len(name)>200: return error('Valid name required')
    with transaction.atomic():
        b=Building.objects.create(name=name,owner=request.user); b.admins.add(request.user); audit(request,b,'create_building',{'name':name})
    return response({'id':b.id,'name':b.name,'is_owner':True},201)

@guard('ADMIN')
@require_http_methods(['GET','POST','DELETE'])
def building_admins(request,bid,uid=None):
    from accounts.models import User
    b=building(request,bid)
    owner_id=b.owner_id or b.admins.order_by('id').values_list('id',flat=True).first()
    if request.user.id!=owner_id:
        return error('Chỉ Admin tạo tòa nhà mới có quyền quản lý Admin khác',403)
    if request.method=='GET':
        return response({'owner_id':owner_id,'admins':[{'id':u.id,'username':u.username,'email':u.email,'is_owner':u.id==owner_id} for u in b.admins.order_by('id')]})
    if request.method=='POST':
        ident=str(body(request).get('identifier','')).strip()
        if not ident: return error('Nhập tên đăng nhập hoặc email của Admin')
        target=User.objects.filter(role='ADMIN',is_active=True,username__iexact=ident).first() or User.objects.filter(role='ADMIN',is_active=True,email__iexact=ident).first()
        if not target: return error('Không tìm thấy tài khoản Admin đang hoạt động phù hợp',404)
        if b.admins.filter(pk=target.pk).exists(): return error('Admin này đã có quyền quản lý tòa nhà')
        with transaction.atomic():
            b.admins.add(target); audit(request,b,'building_add_admin',{'username':target.username})
        return response({'id':target.id,'username':target.username,'email':target.email,'is_owner':False},201)
    if uid is None: return error('Missing admin id')
    if int(uid)==owner_id: return error('Không thể gỡ Admin tạo tòa nhà')
    target=b.admins.filter(pk=uid).first()
    if not target: return error('Admin not found in building',404)
    with transaction.atomic():
        b.admins.remove(target); audit(request,b,'building_remove_admin',{'username':target.username})
    return response({'ok':True})
@guard('ADMIN')
def floors(request,bid):
    b=building(request,bid)
    archived_ids={vid for d in AuditLog.objects.filter(building=b,action='publish').values_list('details',flat=True) for vid in (d.get('old'),d.get('new')) if vid}
    fs=list(b.floors.prefetch_related(Prefetch('versions',queryset=MapVersion.objects.select_related('source').defer('features','graph').order_by('-id'))).order_by('code'))
    return response({**floor_summary([f.code for f in fs]),'floors':[info(f,archived_ids,list(f.versions.all())) for f in fs]})
@guard('ADMIN')
@require_http_methods(['POST'])
def imports(request,bid):
    b=building(request,bid); files=request.FILES.getlist('files[]') or request.FILES.getlist('files')
    if not files: return error('Choose at least one GIS file')
    if len(files)>30 or sum(file.size for file in files)>100*1024*1024: return error('Batch limit is 30 files and 100 MiB')
    codes=[parse_floor_filename(file.name) for file in files]
    if len(set(codes))!=len(codes): return error('Duplicate floor in batch')
    try: mapping=json.loads(request.POST.get('mapping','{}'))
    except ValueError: return error('Invalid mapping JSON')
    if not isinstance(mapping,dict): return error('Mapping must be an object')
    prepared=[]
    for file,code in zip(files,codes):
        if file.size>50*1024*1024: return error('File too large')
        raw=file.read(); digest=hashlib.sha256(raw).hexdigest()
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/file.name; path.write_bytes(raw)
            result=import_floor(path,filename=file.name,mapping=mapping)
        prepared.append((file.name,code,raw,digest,result))
    results=[]
    with transaction.atomic():
        for filename,code,raw,digest,r in prepared:
            f,_=Floor.objects.get_or_create(building=b,code=code)
            src,_=SourceAsset.objects.get_or_create(sha256=digest,defaults={'filename':filename,'content':raw})
            v=MapVersion.objects.filter(floor=f,source=src,mapping=mapping).first()
            if not v:
                graph=build_graph(r['features']) if not r['validation'].get('errors') else {}
                v=MapVersion.objects.create(floor=f,source=src,uploaded_by=request.user,mapping=mapping,features=r['features'],validation=r['validation'],bounds=r.get('bounds',[]),units=r.get('units','relative'),graph=graph)
            results.append({'id':v.id,'floor':code,'validation':v.validation,'source_hash':digest})
        ImportJob.objects.create(building=b,actor=request.user,report={'results':results}); audit(request,b,'import',{'versions':[r['id'] for r in results]})
    return response({'results':results},201)
@guard('ADMIN')
@require_http_methods(['GET','DELETE'])
def version(request,vid):
    v=MapVersion.objects.filter(pk=vid,floor__building__admins=request.user).select_related('floor__building','source').first()
    if not v: return error('Not found',404)
    if request.method=='DELETE':
        if version_status(v.floor,v)!='draft': return error('Only draft versions can be deleted')
        with transaction.atomic():
            f=v.floor; b=f.building; src=v.source; code=f.code
            v.delete()
            if not MapVersion.objects.filter(source=src).exists(): src.delete()
            if not f.versions.exists() and not f.checkpoints.filter(deleted=False).exists() and not FeatureLabelOverride.objects.filter(floor=f).exists():
                f.delete()
            audit(request,b,'version_delete',{'version':vid,'floor':code})
        return response({'ok':True,'deleted':vid})
    old={str(x.get('id')):x for x in (v.floor.published.features if v.floor.published else [])}
    new={str(x.get('id')):x for x in v.features}
    changed=[k for k in old.keys() & new.keys() if old[k].get('geometry')!=new[k].get('geometry')]
    conflicts=[label.feature_id for label in FeatureLabelOverride.objects.filter(floor=v.floor) if label.feature_id not in new or (label.feature_id in old and old[label.feature_id]['properties'].get('name')!=new[label.feature_id]['properties'].get('name'))]
    checkpoint_conflicts=[]
    for cp in v.floor.checkpoints.filter(deleted=False):
        if not validate_point(v.features,(cp.x,cp.y)) or (cp.feature_id and (cp.feature_id not in new or cp.feature_id in changed)): checkpoint_conflicts.append(cp.id)
    diff={'added':sorted(new.keys()-old.keys()),'removed':sorted(old.keys()-new.keys()),'geometry_changed':sorted(changed),'label_conflicts':conflicts,'checkpoint_conflicts':checkpoint_conflicts}
    previous=v.floor.published
    return response({'id':v.id,'floor':v.floor.code,'status':version_status(v.floor,v),'features':decorated_features(v.floor,v),'previous':{'features':decorated_features(v.floor),'bounds':previous.bounds,'units':previous.units} if previous else None,'validation':v.validation,'bounds':v.bounds,'units':v.units,'source_hash':v.source.sha256,'mapping':v.mapping,'diff':diff})
def _publish_version(request,v,decisions):
    if v.validation.get('errors'): raise ValueError(f'Floor {v.floor.code} version {v.id} has validation errors')
    f=Floor.objects.select_for_update().select_related('building').get(pk=v.floor_id)
    if f.building.connector_mapping:
        spatial={item.code:item.published.features for item in Floor.objects.filter(building=f.building,published__isnull=False).select_related('published')}
        spatial[f.code]=v.features
        try: connector_links(spatial,f.building.connector_mapping)
        except ValueError as exc: raise ValueError('Connector mapping conflicts with this version: '+str(exc))
    invalid=[]
    ids={str(x.get('id',x.get('properties',{}).get('featureId',''))) for x in v.features}
    old_features={str(x.get('id')):x for x in (f.published.features if f.published else [])}
    new_features={str(x.get('id')):x for x in v.features}
    conflicting_labels=[]
    for label in FeatureLabelOverride.objects.filter(floor=f):
        key=label.feature_id
        if key in old_features and key in new_features and old_features[key]['properties'].get('name')!=new_features[key]['properties'].get('name'):
            if decisions.get(key) not in ('keep','source'): return {'conflict':key}
            conflicting_labels.append(label)
    for label in conflicting_labels:
        if decisions[label.feature_id]=='source': label.delete()
    for cp in f.checkpoints.filter(deleted=False):
        moved=bool(cp.feature_id and cp.feature_id in old_features and cp.feature_id in new_features and old_features[cp.feature_id].get('geometry') != new_features[cp.feature_id].get('geometry'))
        if not validate_point(v.features,(cp.x,cp.y)) or (cp.feature_id and cp.feature_id not in ids) or moved:
            cp.active=False; cp.revision+=1; cp.save(); cp_revision(request,cp); invalid.append(cp.id)
    conflicts=list(FeatureLabelOverride.objects.filter(floor=f).exclude(feature_id__in=ids).values_list('feature_id',flat=True))
    old=f.published_id; f.published=v; f.save(update_fields=['published']); audit(request,f.building,'publish',{'old':old,'new':v.id,'invalid_checkpoints':invalid,'label_conflicts':conflicts})
    return {'version_id':v.id,'floor':f.code,'invalid_checkpoints':invalid,'label_conflicts':conflicts}

@guard('ADMIN')
@require_http_methods(['POST'])
def publish(request,vid):
    decisions=body(request).get('label_decisions',{})
    if not isinstance(decisions,dict): return error('label_decisions must be an object')
    with transaction.atomic():
        v=MapVersion.objects.select_related('floor__building').filter(pk=vid,floor__building__admins=request.user).first()
        if not v: return error('Not found',404)
        res=_publish_version(request,v,decisions)
        if 'conflict' in res: return response({'error':'Resolve label conflicts before publish','label_conflicts':[res['conflict']]},409)
    return response({'ok':True,'invalid_checkpoints':res['invalid_checkpoints'],'label_conflicts':res['label_conflicts']})

@guard('ADMIN')
@require_http_methods(['POST'])
def publish_batch(request,bid):
    b=building(request,bid); d=body(request)
    vids=d.get('version_ids')
    if not isinstance(vids,list) or not vids: return error('Select at least one version to publish')
    decisions=d.get('label_decisions',{})
    if not isinstance(decisions,dict): return error('label_decisions must be an object')
    results=[]
    with transaction.atomic():
        versions={v.id:v for v in MapVersion.objects.select_related('floor__building').filter(pk__in=vids,floor__building=b)}
        for vid in vids:
            v=versions.get(vid)
            if not v: raise ValueError(f'Version {vid} not found in building')
            res=_publish_version(request,v,decisions)
            if 'conflict' in res:
                transaction.set_rollback(True)
                return response({'error':f'Resolve label conflicts on {v.floor.code} before publish','label_conflicts':[res['conflict']]},409)
            results.append(res)
    return response({'ok':True,'published':[r['floor'] for r in results],'results':results})
@guard('ADMIN')
def connectors(request,bid):
    b=building(request,bid)
    if request.method=='GET': return response({'connectors':b.connector_mapping})
    if request.method!='PATCH': return error('Method not allowed',405)
    links=body(request).get('connectors')
    if not isinstance(links,list) or len(links)>1000: return error('Expected connector mapping list')
    fs=Floor.objects.filter(building=b,published__isnull=False).select_related('published')
    connector_links({f.code:f.published.features for f in fs},links)
    with transaction.atomic():
        old=b.connector_mapping; b.connector_mapping=links; b.save(update_fields=['connector_mapping']); audit(request,b,'connector_mapping',{'old':old,'new':links})
    return response({'connectors':links})

@guard('ADMIN')
@require_http_methods(['GET'])
def suggest_connectors(request,bid):
    b=building(request,bid)
    fs=list(Floor.objects.filter(building=b,published__isnull=False).select_related('published'))
    if len(fs)<2: return error('Need at least 2 published floors to suggest connectors')
    rank=lambda code: -1 if code=='FB' else int(code[1:])*(-1 if code.startswith('B') else 1)
    fs.sort(key=lambda f: rank(f.code))
    floors_map={f.code:f.published.features for f in fs}
    existing={(l.get('connector_id'),l.get('from',{}).get('floor'),l.get('to',{}).get('floor')) for l in (b.connector_mapping or [])}
    suggestions=[]
    for f1,f2 in zip(fs,fs[1:]):
        c1={f['properties']['id']:f['properties'] for f in f1.published.features if f['properties'].get('role')=='connector'}
        c2={f['properties']['id']:f['properties'] for f in f2.published.features if f['properties'].get('role')=='connector'}
        for fid in sorted(set(c1)&set(c2)):
            p1,p2=c1[fid],c2[fid]
            cid,ctype=p1.get('connector_id'),p1.get('connector_type')
            if not cid or cid!=p2.get('connector_id') or ctype!=p2.get('connector_type'): continue
            if (cid,f1.code,f2.code) in existing or (cid,f2.code,f1.code) in existing: continue
            try:
                pt1=target_access_point(f1.published.features,fid)
                pt2=target_access_point(f2.published.features,fid)
                item={'connector_id':cid,'type':ctype,'direction':'both','cost':15,'verified':False,'evidence':f'Auto-suggested {f1.code}/{f2.code} {cid}','from':{'floor':f1.code,'feature_id':fid,'point':pt1},'to':{'floor':f2.code,'feature_id':fid,'point':pt2}}
                connector_links({f1.code:floors_map[f1.code],f2.code:floors_map[f2.code]},[item])
                suggestions.append(item)
            except ValueError:
                continue
    return response({'suggested':suggestions,'existing':b.connector_mapping or []})

@guard('ADMIN')
@require_http_methods(['GET'])
def connector_catalog(request,bid):
    b=building(request,bid)
    fs=list(Floor.objects.filter(building=b,published__isnull=False).select_related('published').defer('published__graph'))
    rank=lambda code: -1 if code=='FB' else int(code[1:])*(-1 if code.startswith('B') else 1)
    fs.sort(key=lambda f: rank(f.code))
    floor_codes=[f.code for f in fs]
    access_pts={}
    connectors_by_floor={}
    elevators_map={}
    for f in fs:
        feats=f.published.features
        cmap={}
        for feat in feats:
            p=feat['properties']
            if p.get('role')!='connector' or not p.get('connector_id'): continue
            fid=p['id']
            try: pt=target_access_point(feats,fid)
            except ValueError: continue
            access_pts[(f.code,fid)]=pt
            cmap[fid]=p
            if p.get('connector_type')=='elevator':
                cid=p['connector_id']
                entry=elevators_map.setdefault(cid,{'connector_id':cid,'name':p.get('name') or cid,'stops':[]})
                entry['stops'].append({'floor':f.code,'feature_id':fid,'point':pt})
        connectors_by_floor[f.code]=cmap
    pairs=[]
    for f1,f2 in zip(fs,fs[1:]):
        c1,c2=connectors_by_floor[f1.code],connectors_by_floor[f2.code]
        items=[]
        for fid in sorted(set(c1)&set(c2)):
            p1,p2=c1[fid],c2[fid]
            cid,ctype=p1.get('connector_id'),p1.get('connector_type')
            if not cid or cid!=p2.get('connector_id') or ctype!=p2.get('connector_type') or ctype=='elevator': continue
            items.append({'connector_id':cid,'name':p1.get('name') or cid,'type':ctype,'from':{'floor':f1.code,'feature_id':fid,'point':access_pts[(f1.code,fid)]},'to':{'floor':f2.code,'feature_id':fid,'point':access_pts[(f2.code,fid)]}})
        pairs.append({'from_floor':f1.code,'to_floor':f2.code,'connectors':items})
    return response({'floors':floor_codes,'pairs':pairs,'elevators':list(elevators_map.values()),'existing':b.connector_mapping or []})
@guard('ADMIN')
def features(request,bid):
    f=floor(building(request,bid),request.GET.get('floor','')); return response({'features':decorated_features(f)})
@guard('ADMIN')
def labels(request,bid,fid):
    b=building(request,bid); d=body(request) if request.method=='PATCH' else request.GET; f=floor(b,d.get('floor',''))
    if not f.published: return error('Floor unpublished')
    ids={str(x.get('id',x.get('properties',{}).get('featureId',''))) for x in f.published.features}
    if fid not in ids: return error('Feature not found',404)
    item=next(x for x in f.published.features if str(x.get('id'))==fid)
    if item.get('properties',{}).get('role') not in ('unit','poi'): return error('Only unit and POI names can be changed')
    with transaction.atomic():
        current=FeatureLabelOverride.objects.filter(floor=f,feature_id=fid).first(); old=current.name if current else None
        if request.method=='DELETE':
            if current: current.delete()
            new=None
        elif request.method=='PATCH':
            new=str(d.get('name','')).strip()
            if not new or len(new)>255: return error('Valid name required')
            if current: current.name=new; current.revision+=1; current.save()
            else: FeatureLabelOverride.objects.create(floor=f,feature_id=fid,name=new)
        else: return error('Method not allowed',405)
        audit(request,b,'label',{'floor':f.code,'feature_id':fid,'old':old,'new':new})
    return response({'ok':True})
def apply_cp(c,d):
    for k in ('name','feature_id'):
        if k in d: setattr(c,k,str(d[k]).strip())
    for k in ('x','y'):
        if k in d:
            val=float(d[k])
            if not math.isfinite(val): raise ValueError('Invalid coordinate')
            setattr(c,k,val)
    if 'active' in d:
        if not isinstance(d['active'],bool): raise ValueError('Invalid active value')
        c.active=d['active']
    if d.get('verified') not in (None,False): raise ValueError('Field verification requires separate field survey')
    c.verified=False
    if not c.name or len(c.name)>200: raise ValueError('Checkpoint name required')
    if not c.floor.published or not validate_point(c.floor.published.features,(c.x,c.y)): raise ValueError('Checkpoint must be on walkable space outside obstacles')
    if c.feature_id:
        ids={str(x.get('id',x.get('properties',{}).get('featureId',''))) for x in c.floor.published.features}
        if c.feature_id not in ids: raise ValueError('Linked feature not found')
@guard('ADMIN')
def checkpoints(request,bid):
    b=building(request,bid)
    if request.method=='GET': return response({'checkpoints':[serialize_cp(c) for c in Checkpoint.objects.filter(floor__building=b,deleted=False).select_related('floor')]})
    if request.method!='POST': return error('Method not allowed',405)
    d=body(request); f=floor(b,d.get('floor',''))
    try:
        c=Checkpoint(floor=f,x=float(d['x']),y=float(d['y'])); apply_cp(c,d)
    except (KeyError,TypeError,ValueError): return error('Invalid checkpoint or location')
    with transaction.atomic(): c.save(); cp_revision(request,c); audit(request,b,'checkpoint_create',serialize_cp(c))
    return response(serialize_cp(c),201)

@guard('ADMIN')
@require_http_methods(['POST'])
def import_checkpoints(request,bid):
    b=building(request,bid); d=body(request)
    payload=d.get('data')
    activate_default=bool(d.get('activate_all',False))
    if not isinstance(payload,dict) or not payload: return error('Expected JSON object keyed by floor code, e.g. {"F1": [...]}')
    published={f.code:f for f in Floor.objects.filter(building=b,published__isnull=False).select_related('published')}
    created,skipped=[],[]
    with transaction.atomic():
        for code,items in payload.items():
            if not isinstance(items,list):
                skipped.append({'floor':str(code),'name':'','reason':'Floor value must be an array'}); continue
            f=published.get(code)
            if not f:
                skipped.append({'floor':str(code),'name':'','reason':'Floor is not published'}); continue
            ids={str(x.get('id',x.get('properties',{}).get('featureId',''))) for x in f.published.features}
            existing_names=set(Checkpoint.objects.filter(floor=f,deleted=False).values_list('name',flat=True))
            for idx,item in enumerate(items):
                if not isinstance(item,dict):
                    skipped.append({'floor':code,'name':f'#{idx+1}','reason':'Item must be an object'}); continue
                name=str(item.get('name','')).strip()
                if not name or len(name)>200:
                    skipped.append({'floor':code,'name':f'#{idx+1}','reason':'Missing or invalid name (1-200 chars)'}); continue
                pt=item.get('point')
                if isinstance(pt,list) and len(pt)==2:
                    raw_x,raw_y=pt[0],pt[1]
                elif 'x' in item and 'y' in item:
                    raw_x,raw_y=item['x'],item['y']
                else:
                    skipped.append({'floor':code,'name':name,'reason':'Missing point [x, y]'}); continue
                try:
                    x,y=float(raw_x),float(raw_y)
                except (TypeError,ValueError):
                    skipped.append({'floor':code,'name':name,'reason':'Coordinates must be finite numbers'}); continue
                if not (math.isfinite(x) and math.isfinite(y)) or not validate_point(f.published.features,(x,y)):
                    skipped.append({'floor':code,'name':name,'reason':'Point is outside walkable area'}); continue
                fid=str(item.get('feature_id') or '').strip()
                if fid and fid not in ids:
                    fid=''
                if name in existing_names:
                    skipped.append({'floor':code,'name':name,'reason':'Duplicate checkpoint name on floor'}); continue
                active=bool(item['active']) if 'active' in item else activate_default
                cp=Checkpoint.objects.create(floor=f,name=name,x=x,y=y,feature_id=fid,active=active,verified=False)
                cp_revision(request,cp); existing_names.add(name); created.append(serialize_cp(cp))
        audit(request,b,'checkpoint_import',{'created':len(created),'skipped':len(skipped)})
    return response({'created':created,'skipped':skipped,'total_created':len(created),'total_skipped':len(skipped)},201)
@guard('ADMIN')
def checkpoint(request,cid):
    c=Checkpoint.objects.select_related('floor__building','floor__published').filter(pk=cid,floor__building__admins=request.user,deleted=False).first()
    if not c: return error('Not found',404)
    with transaction.atomic():
        old=serialize_cp(c)
        if request.method=='DELETE': c.deleted=True; c.active=False
        elif request.method=='PATCH':
            try: apply_cp(c,body(request))
            except (TypeError,ValueError) as e: return error(e)
        else: return error('Method not allowed',405)
        c.revision+=1; c.save(); cp_revision(request,c); audit(request,c.floor.building,'checkpoint_update',{'old':old,'new':serialize_cp(c),'deleted':c.deleted})
    return response(serialize_cp(c))
@guard('ADMIN')
def qr(request,cid):
    c=Checkpoint.objects.filter(pk=cid,floor__building__admins=request.user,active=True,deleted=False).first()
    if not c: return error('Active checkpoint not found',404)
    import qrcode, qrcode.image.svg
    import io
    img=qrcode.make(request.build_absolute_uri('/?checkpoint='+str(c.id)),image_factory=qrcode.image.svg.SvgPathImage)
    buf=io.BytesIO(); img.save(buf); return HttpResponse(buf.getvalue(),content_type='image/svg+xml')
@public
def public_buildings(request):
    return response({'buildings':list(Building.objects.filter(floors__published__isnull=False).distinct().values('id','name'))})
@public
def public_floors(request,bid):
    fs=list(Floor.objects.filter(building_id=bid,published__isnull=False).order_by('code')); return response({**floor_summary([f.code for f in fs]),'floors':[{'code':f.code,'version':f.published_id} for f in fs]})
@public
def public_floor(request,bid,code):
    f=Floor.objects.select_related('published').filter(building_id=bid,code=code,published__isnull=False).first()
    if not f: return error('Not found',404)
    return response({'floor':code,'version':f.published_id,'features':decorated_features(f),'bounds':f.published.bounds,'units':f.published.units})
@public
def search(request,bid):
    normalize=lambda text: ''.join(ch for ch in unicodedata.normalize('NFD',str(text).casefold().replace('đ','d')) if unicodedata.category(ch)!='Mn')
    query=normalize(request.GET.get('q','').strip()); results=[]
    if query:
        for f in Floor.objects.filter(building_id=bid,published__isnull=False).select_related('published'):
            for item in decorated_features(f):
                p=item.get('properties',{}); name=str(p.get('name',''))
                if query in normalize(name) and p.get('role') in ('unit','poi','connector','access'):
                    results.append({'floor':f.code,'id':str(item.get('id',p.get('featureId',''))),'name':name,'role':p.get('role')})
    return response({'results':results[:100]})
@public
def public_checkpoints(request,bid):
    return response({'checkpoints':[serialize_cp(c) for c in Checkpoint.objects.filter(floor__building_id=bid,floor__published__isnull=False,active=True,deleted=False).select_related('floor')]})
@public
def public_checkpoint(request,cid):
    c=Checkpoint.objects.filter(pk=cid,floor__published__isnull=False,active=True,deleted=False).select_related('floor').first()
    if not c: return error('Checkpoint inactive or not found',404)
    return response(serialize_cp(c))
@public
@require_http_methods(['POST'])
def routes(request):
    d=body(request); bid=d.get('building_id'); c=Checkpoint.objects.select_related('floor').filter(pk=d.get('checkpoint_id'),floor__building_id=bid,active=True,deleted=False,floor__published__isnull=False).first()
    if not c: return error('Checkpoint inactive or not found',404)
    fs=list(Floor.objects.filter(building_id=bid,published__isnull=False).select_related('published'))
    target=next((f for f in fs if f.code==d.get('target_floor')),None)
    if not target: return error('Target floor not found',404)
    target_id=str(d.get('target_feature_id','')); access=access_point_info(target.published.features,target_id); end=access['point']
    data={f.code:decorated_features(f) for f in fs}
    b=Building.objects.get(pk=bid)
    result=route_building(data,c.floor.code,(c.x,c.y),target.code,end,b.connector_mapping,cart=bool(d.get('cart',False)))
    result['target_floor']=target.code; result['target_feature_id']=target_id
    result['steps']=route_steps(result['segments'],data)
    result['destination_access']=access
    used={segment['floor'] for segment in result['segments']} | {target.code}; versions={f.code:f.published_id for f in fs if f.code in used}; result.update({'map_versions':versions,'checkpoint_revision':c.revision,'unverified':True,'connector_mapping_hash':hashlib.sha256(json.dumps(b.connector_mapping,sort_keys=True).encode()).hexdigest() if len(versions)>1 else None})
    if not request.session.session_key: request.session.create()
    r=RouteSession.objects.create(building_id=bid,checkpoint=c,session_key=request.session.session_key,checkpoint_revision=c.revision,map_versions=versions,result=result)
    result['id']=r.id; return response(result,201)
@public
def route_detail(request,rid):
    r=RouteSession.objects.select_related('checkpoint').filter(pk=rid,session_key=request.session.session_key).first() if request.session.session_key else None
    if not r: return error('Not found',404)
    current={f.code:f.published_id for f in Floor.objects.filter(building=r.building,published__isnull=False,code__in=r.map_versions)}
    target_floor=Floor.objects.filter(building=r.building,code=r.result.get('target_floor'),published__isnull=False).select_related('published').first()
    name=None
    if target_floor:
        target=next((x for x in decorated_features(target_floor) if str(x.get('id'))==r.result.get('target_feature_id')),None)
        if target: name=target.get('properties',{}).get('name')
    mapping_hash=hashlib.sha256(json.dumps(r.building.connector_mapping,sort_keys=True).encode()).hexdigest()
    stale=current!=r.map_versions or r.checkpoint.revision!=r.checkpoint_revision or not r.checkpoint.active or r.checkpoint.deleted or (r.result.get('connector_mapping_hash') is not None and r.result['connector_mapping_hash']!=mapping_hash)
    result={**r.result,'id':r.id,'target_name':name,'stale':stale}
    if not stale:
        maps={f.code:decorated_features(f) for f in Floor.objects.filter(building=r.building,code__in=current).select_related('published')}
        result['steps']=route_steps(r.result['segments'],maps)
    return response(result)
