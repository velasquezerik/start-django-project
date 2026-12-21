from django.core.management.base import BaseCommand

from apps.misc.tasks import task_dummy


class Command(BaseCommand):
    help = 'Queue the sample task, to check that the worker is running'

    def handle(self, *args, **options):
        task_dummy.delay(1, 2)
