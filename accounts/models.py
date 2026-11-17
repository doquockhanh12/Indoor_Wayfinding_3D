from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.db.models import Q
class RestrictedUserManager(UserManager):
    def create_superuser(self, *args, **kwargs):
        raise ValueError('Django superusers are disabled')

class User(AbstractUser):
    objects = RestrictedUserManager()
    role = models.CharField(max_length=16, choices=[('SUPERADMIN','SUPERADMIN'),('ADMIN','ADMIN')], default='ADMIN')
    created_by = models.ForeignKey('self',null=True,blank=True,on_delete=models.SET_NULL)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['role'],condition=Q(role='SUPERADMIN'),name='one_superadmin'), models.CheckConstraint(condition=~Q(role='SUPERADMIN') | Q(username='superadmin',is_staff=False,is_superuser=False),name='restricted_owner_identity'), models.CheckConstraint(condition=Q(is_staff=False,is_superuser=False),name='no_django_privileges')]
    def save(self,*args,**kwargs):
        if self.pk:
            old=type(self).objects.filter(pk=self.pk).values('role','username').first()
            if old and (old['role']=='SUPERADMIN' or self.role=='SUPERADMIN') and (old['role']!=self.role or old['username']!=self.username): raise ValueError('Owner identity is immutable')
        super().save(*args,**kwargs)
    def delete(self,*args,**kwargs):
        if self.role=='SUPERADMIN': raise ValueError('Owner cannot be deleted')
        return super().delete(*args,**kwargs)
class AdminAccountAudit(models.Model):
    actor = models.ForeignKey(User,null=True,on_delete=models.SET_NULL,related_name='+')
    subject = models.CharField(max_length=150)
    action = models.CharField(max_length=40)
    details = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
class ResetGrant(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    token_hash = models.CharField(max_length=64,unique=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True,blank=True)
