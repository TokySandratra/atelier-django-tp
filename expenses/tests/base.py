"""Shared fixtures: three users, one wallet shared by two of them."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from wallets.models import Membership, Wallet

User = get_user_model()


class WalletTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.alice = User.objects.create_user("alice", password="pass", first_name="Alice")
        cls.bob = User.objects.create_user("bob", password="pass", first_name="Bob")
        cls.outsider = User.objects.create_user("eve", password="pass", first_name="Eve")
        cls.wallet = Wallet.objects.create(name="Vacances", owner=cls.alice)
        Membership.objects.create(wallet=cls.wallet, user=cls.alice)
        Membership.objects.create(wallet=cls.wallet, user=cls.bob)

    def add_expense(self, amount, paid_by, description="Dépense", wallet=None):
        from expenses.models import Expense

        return Expense.objects.create(
            wallet=wallet or self.wallet, description=description, amount=Decimal(amount), paid_by=paid_by
        )
