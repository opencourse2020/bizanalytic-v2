from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.ingestion.models import Dataset, SourceFile
from apps.ingestion.source_storage import remove_reserved_file


class Command(BaseCommand):
    help = "Audit or remove abandoned source reservations. Referenced and finalized source files are excluded."

    def add_arguments(self, parser):
        parser.add_argument(
            "--before", required=True, help="Explicit ISO timestamp with UTC offset"
        )
        parser.add_argument(
            "--apply", action="store_true", help="Remove eligible, unreferenced reservations"
        )

    def handle(self, *args, **options):
        try:
            cutoff = parse_datetime(options["before"])
        except ValueError as exc:
            raise CommandError("Use a valid ISO timestamp.") from exc
        if not cutoff or timezone.is_naive(cutoff) or cutoff >= timezone.now():
            raise CommandError("Use an explicit past timestamp including its UTC offset.")
        apply = options["apply"]
        ids = SourceFile.objects.filter(created_at__lt=cutoff, versions__isnull=True).values_list(
            "id", flat=True
        )
        eligible = 0
        for source_id in ids.iterator(chunk_size=100):
            with transaction.atomic():
                source = (
                    SourceFile.objects.select_for_update(of=("self",))
                    .select_related("dataset")
                    .filter(pk=source_id, created_at__lt=cutoff)
                    .first()
                )
                if (
                    not source
                    or source.versions.exists()
                    or not remove_reserved_file(source, apply=apply)
                ):
                    continue
                eligible += 1
                if apply:
                    dataset = Dataset.objects.select_for_update().get(pk=source.dataset_id)
                    source.delete()
                    if (
                        not dataset.versions.exists()
                        and not SourceFile.objects.filter(dataset=dataset).exists()
                    ):
                        dataset.delete()
        self.stdout.write(
            f"{'Removed' if apply else 'Eligible reservations (dry run)'}: {eligible}"
        )
