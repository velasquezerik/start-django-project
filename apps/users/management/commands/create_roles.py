from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.users.roles import ROLES


def find_permission(name):
    app_label, _, codename = name.partition(".")
    try:
        return Permission.objects.get(content_type__app_label=app_label, codename=codename)
    except Permission.DoesNotExist:
        raise CommandError(f"There is no permission {name!r}. Check apps/users/roles.py, and run migrate first.")


class Command(BaseCommand):
    help = "Create the default roles that do not exist yet. Existing groups are left as they are."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Also give existing default roles exactly the permissions in apps/users/roles.py.",
        )

    @transaction.atomic
    def handle(self, *args, reset, **options):
        for name, permission_names in ROLES.items():
            group, created = Group.objects.get_or_create(name=name)
            if not (created or reset):
                continue
            group.permissions.set([find_permission(permission) for permission in permission_names])
            self.stdout.write(f"{'Created' if created else 'Reset'} role {name!r}")
