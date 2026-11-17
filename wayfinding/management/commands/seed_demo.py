import hashlib, json
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from accounts.models import User
from wayfinding.models import Building, Floor, SourceAsset, MapVersion, AuditLog
from wayfinding.gis import import_floor, build_graph, connector_links
class Command(BaseCommand):
    help='Import prepared immutable demo sources for an existing admin, with no active checkpoints.'
    def add_arguments(self,parser):
        parser.add_argument('--admin',required=True)
    def handle(self,*args,**opts):
        admin=User.objects.filter(username=opts['admin'],role='ADMIN',is_active=True).first()
        if not admin: raise CommandError('An existing active ADMIN is required.')
        base=Path(settings.BASE_DIR)/'data'/'demo'
        manifest=json.loads((base/'manifest.json').read_text(encoding='utf-8'))
        prepared=[]
        for entry in manifest['floors']:
            p=base/entry['filename']; raw=p.read_bytes(); digest=hashlib.sha256(raw).hexdigest()
            if digest!=entry['asset_hash']: raise CommandError('Asset hash does not match manifest: '+p.name)
            result=import_floor(p)
            if result['validation']['errors']: raise CommandError('Validation failed for '+p.name+': '+str(result['validation']['errors']))
            prepared.append((entry,p,raw,digest,result,build_graph(result['features'])))
        links=json.loads((base/manifest['connector_mapping']).read_text(encoding='utf-8'))
        connector_links({entry['floor']:r['features'] for entry,p,raw,digest,r,graph in prepared},links)
        with transaction.atomic():
            b,created=Building.objects.get_or_create(name='Vạn Hạnh Mall',defaults={'connector_mapping':links})
            if not created and not b.admins.filter(pk=admin.pk).exists(): raise CommandError('Existing building is outside this admin scope.')
            b.admins.add(admin); b.connector_mapping=links; b.save()
            for entry,p,raw,digest,r,graph in prepared:
                f,_=Floor.objects.get_or_create(building=b,code=entry['floor'])
                source,_=SourceAsset.objects.get_or_create(sha256=digest,defaults={'filename':p.name,'content':raw})
                v,_=MapVersion.objects.get_or_create(floor=f,source=source,mapping={},defaults={'uploaded_by':admin,'features':r['features'],'validation':r['validation'],'bounds':r['bounds'],'units':r['units'],'graph':graph})
                if f.published_id is None: f.published=v; f.save(update_fields=['published'])
            AuditLog.objects.create(actor=admin,building=b,action='seed_demo',details={'source_hash':manifest['source_hash']})
        self.stdout.write(f'Demo building {b.pk} loaded; no checkpoints activated; all locations UNVERIFIED.')
