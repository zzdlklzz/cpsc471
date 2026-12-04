from django.core.management.base import BaseCommand
from core.routines import install_routines


class Command(BaseCommand):
    help = 'Install/replace EvacBridge read procedures without changing table data.'

    def handle(self, *args, **options):
        install_routines()
        self.stdout.write(self.style.SUCCESS('Installed three EvacBridge read procedures.'))
