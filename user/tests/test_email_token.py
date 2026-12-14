from datetime import timedelta

from django.test import TestCase

from user.models import EmailConfirmationToken
from user.tests.helpers import age_token, make_user


class TestEmailConfirmationToken(TestCase):
    def setUp(self):
        self.user = make_user()

    def test_fresh_token_not_expired(self):
        token = EmailConfirmationToken.objects.create(user=self.user)
        self.assertFalse(token.is_expired)

    def test_old_token_expired(self):
        token = EmailConfirmationToken.objects.create(user=self.user)
        age_token(token, timedelta(hours=24, minutes=1))
        self.assertTrue(token.is_expired)

    def test_token_just_under_lifetime_not_expired(self):
        token = EmailConfirmationToken.objects.create(user=self.user)
        age_token(token, timedelta(hours=23, minutes=59))
        self.assertFalse(token.is_expired)

    def test_generate_token_replaces_old_tokens(self):
        old = EmailConfirmationToken.objects.create(user=self.user)
        new = EmailConfirmationToken.generate_token(self.user)

        self.assertNotEqual(old.pk, new.pk)
        self.assertEqual(self.user.email_confirmation_token.count(), 1)
        self.assertFalse(
            EmailConfirmationToken.objects.filter(pk=old.pk).exists()
        )

    def test_generate_token_keeps_other_users_tokens(self):
        other = make_user("other@example.com")
        other_token = EmailConfirmationToken.objects.create(user=other)

        EmailConfirmationToken.generate_token(self.user)

        self.assertTrue(
            EmailConfirmationToken.objects.filter(pk=other_token.pk).exists()
        )

    def test_tokens_deleted_with_user(self):
        EmailConfirmationToken.objects.create(user=self.user)
        self.user.delete()
        self.assertEqual(EmailConfirmationToken.objects.count(), 0)
