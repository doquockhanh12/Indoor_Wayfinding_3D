import os
from django.core.management.base import BaseCommand, CommandError
from accounts.models import User
class Command(BaseCommand):
    help = 'Create the single restricted system owner from an environment secret.'
    def handle(self,*args,**options):
        owner=User.objects.filter(role='SUPERADMIN').first()
        if owner:
            if owner.username != 'superadmin' or owner.is_superuser or owner.is_staff:
                raise CommandError('Invalid existing owner; resolve through secure recovery.')
            self.stdout.write('Superadmin already exists.')
            return
        password=os.environ.get('SUPERADMIN_PASSWORD')
        if not password or len(password)<10: raise CommandError('Set SUPERADMIN_PASSWORD to a secret of at least 10 characters.')
        if User.objects.filter(username='superadmin').exists(): raise CommandError('Username already exists.')
        User.objects.create_user(username='superadmin',password=password,role='SUPERADMIN',is_staff=False,is_superuser=False)
        self.stdout.write('Superadmin created.')
