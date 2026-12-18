from datetime import timedelta
from io import StringIO

from axes.models import AccessAttempt, AccessAttemptExpiration
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone


class PurgeExpiredLoginAttemptsTests(TestCase):
    def create_attempt(self, ip_address, expires_at):
        attempt = AccessAttempt.objects.create(
            user_agent="test-agent",
            ip_address=ip_address,
            username="synthetic-user",
            http_accept="text/html",
            path_info="/admin/login/",
            get_data="",
            post_data="",
            failures_since_start=1,
        )
        AccessAttemptExpiration.objects.create(
            access_attempt=attempt,
            expires_at=expires_at,
        )
        return attempt

    def test_command_removes_expired_attempts_and_keeps_active_ones(self):
        expired_attempt = self.create_attempt(
            "192.0.2.10",
            timezone.now() - timedelta(seconds=1),
        )
        active_attempt = self.create_attempt(
            "192.0.2.11",
            timezone.now() + timedelta(minutes=15),
        )

        call_command("purge_expired_login_attempts")

        self.assertFalse(
            AccessAttempt.objects.filter(pk=expired_attempt.pk).exists()
        )
        self.assertTrue(AccessAttempt.objects.filter(pk=active_attempt.pk).exists())

    def test_dry_run_reports_expired_attempts_without_deleting_them(self):
        attempt = self.create_attempt(
            "192.0.2.12",
            timezone.now() - timedelta(seconds=1),
        )
        output = StringIO()

        call_command("purge_expired_login_attempts", dry_run=True, stdout=output)

        self.assertIn("1 expired", output.getvalue())
        self.assertTrue(AccessAttempt.objects.filter(pk=attempt.pk).exists())
