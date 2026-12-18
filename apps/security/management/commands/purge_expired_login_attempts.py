from axes.models import AccessAttempt
from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = "Remove login-attempt records whose Axes expiration has passed."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Report the number of expired records without deleting them.",
        )

    def handle(self, *args, **options):
        expired_attempts = AccessAttempt.objects.filter(
            expiration__expires_at__lte=timezone.now(),
        )
        expired_count = expired_attempts.count()

        if options["dry_run"]:
            self.stdout.write(
                f"{expired_count} expired login-attempt record(s) would be removed."
            )
            return

        expired_attempts.delete()
        self.stdout.write(
            self.style.SUCCESS(
                f"Removed {expired_count} expired login-attempt record(s)."
            )
        )
