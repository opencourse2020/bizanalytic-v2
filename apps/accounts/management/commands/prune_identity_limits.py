from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import IdentityRateBucket


class Command(BaseCommand):
    help = "Remove identity rate-limit buckets older than one day."

    def handle(self, *args, **options):
        count, _ = IdentityRateBucket.objects.filter(
            window_start__lt=timezone.now() - timedelta(days=1)
        ).delete()
        self.stdout.write(f"Removed {count} expired identity rate-limit buckets.")
