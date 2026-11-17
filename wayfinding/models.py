from django.db import models
from django.conf import settings
class Building(models.Model):
    name=models.CharField(max_length=200)
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL,related_name='owned_buildings')
    connector_mapping=models.JSONField(default=list)
    admins=models.ManyToManyField(settings.AUTH_USER_MODEL,related_name='buildings')
    created_at=models.DateTimeField(auto_now_add=True)
class Floor(models.Model):
    building=models.ForeignKey(Building,on_delete=models.CASCADE,related_name='floors')
    code=models.CharField(max_length=20)
    published=models.ForeignKey('MapVersion',null=True,blank=True,on_delete=models.SET_NULL,related_name='+')
    class Meta:
        constraints=[models.UniqueConstraint(fields=['building','code'],name='building_floor_unique')]
class SourceAsset(models.Model):
    sha256=models.CharField(max_length=64,unique=True)
    filename=models.CharField(max_length=255)
    content=models.BinaryField()
    created_at=models.DateTimeField(auto_now_add=True)
class MapVersion(models.Model):
    floor=models.ForeignKey(Floor,on_delete=models.CASCADE,related_name='versions')
    source=models.ForeignKey(SourceAsset,on_delete=models.PROTECT)
    uploaded_by=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,on_delete=models.SET_NULL)
    mapping=models.JSONField(default=dict)
    features=models.JSONField(default=list)
    validation=models.JSONField(default=dict)
    bounds=models.JSONField(default=list)
    units=models.CharField(max_length=40,default='relative')
    graph=models.JSONField(default=dict)
    created_at=models.DateTimeField(auto_now_add=True)
class FeatureLabelOverride(models.Model):
    floor=models.ForeignKey(Floor,on_delete=models.CASCADE)
    feature_id=models.CharField(max_length=255)
    name=models.CharField(max_length=255)
    revision=models.PositiveIntegerField(default=1)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['floor','feature_id'],name='floor_label_unique')]
class Checkpoint(models.Model):
    floor=models.ForeignKey(Floor,on_delete=models.CASCADE,related_name='checkpoints')
    name=models.CharField(max_length=200)
    x=models.FloatField(); y=models.FloatField()
    feature_id=models.CharField(max_length=255,blank=True)
    active=models.BooleanField(default=False)
    verified=models.BooleanField(default=False)
    deleted=models.BooleanField(default=False)
    revision=models.PositiveIntegerField(default=1)
class CheckpointRevision(models.Model):
    checkpoint=models.ForeignKey(Checkpoint,on_delete=models.CASCADE,related_name='history')
    actor=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,on_delete=models.SET_NULL)
    snapshot=models.JSONField(default=dict)
    created_at=models.DateTimeField(auto_now_add=True)
class AuditLog(models.Model):
    actor=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,on_delete=models.SET_NULL)
    building=models.ForeignKey(Building,null=True,on_delete=models.CASCADE)
    action=models.CharField(max_length=50)
    details=models.JSONField(default=dict)
    created_at=models.DateTimeField(auto_now_add=True)
class ImportJob(models.Model):
    building=models.ForeignKey(Building,on_delete=models.CASCADE)
    actor=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,on_delete=models.SET_NULL)
    report=models.JSONField(default=dict)
    created_at=models.DateTimeField(auto_now_add=True)
class RouteSession(models.Model):
    building=models.ForeignKey(Building,on_delete=models.CASCADE)
    checkpoint=models.ForeignKey(Checkpoint,on_delete=models.CASCADE)
    session_key=models.CharField(max_length=40,default="")
    checkpoint_revision=models.PositiveIntegerField()
    map_versions=models.JSONField(default=dict)
    result=models.JSONField(default=dict)
    created_at=models.DateTimeField(auto_now_add=True)

