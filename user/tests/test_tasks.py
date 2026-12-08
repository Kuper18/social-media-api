from django.conf import settings
from django.core import mail
from django.test import TestCase

from user.models import EmailConfirmationToken
from user.tasks import send_confirmation_email, send_password_reset_email
from user.tests.helpers import make_user


class TestEmailTasks(TestCase):
    def test_send_confirmation_email(self):
        token = EmailConfirmationToken.objects.create(user=make_user())

        send_confirmation_email(
            user_email="test@example.com",
            user_first_name="John",
            token_id=str(token.pk),
        )

        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertEqual(msg.to, ["test@example.com"])
        self.assertEqual(msg.subject, "Confirm your email")
        self.assertEqual(msg.from_email, settings.DEFAULT_FROM_EMAIL)
        self.assertIn("John", msg.body)
        self.assertIn(f"/confirm-email/{token.pk}/", msg.body)

    def test_send_password_reset_email(self):
        send_password_reset_email(
            token="abc-123", user_email="test@example.com", uid="MQ"
        )

        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertEqual(msg.to, ["test@example.com"])
        self.assertIn("/reset-password/MQ/abc-123/", msg.body)
