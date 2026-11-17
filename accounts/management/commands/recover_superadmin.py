import getpass
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from accounts.models import User, AdminAccountAudit
from accounts.views import revoke_sessions

class Command(BaseCommand):
    help = 'Local deployment recovery of existing owner; password entered without echo.'

    def handle(self, *args, **options):
        owner=User.objects.filter(username='superadmin',role='SUPERADMIN').first()
        if not owner: raise CommandError('Run bootstrap_superadmin first.')
        password=getpass.getpass('New owner password: ')
        if password!=getpass.getpass('Confirm password: '): raise CommandError('Passwords differ.')
        try: validate_password(password,owner)
        except ValidationError as exc: raise CommandError('; '.join(exc.messages))
        with transaction.atomic():
            owner.set_password(password);owner.save(update_fields=['password'])
            revoke_sessions(owner)
            AdminAccountAudit.objects.create(actor=owner,subject=owner.username,action='cli_recovery')
        self.stdout.write('Owner password reset; previous sessions revoked.')
