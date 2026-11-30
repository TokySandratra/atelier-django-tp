"""Bonus · virements minimisés et piège du N+1.

    python manage.py test expenses.tests.test_bonus
"""

from decimal import Decimal

from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from expenses.services import minimize_transfers

from .base import WalletTestCase


class SettlementTests(WalletTestCase):
    def settle(self, balances):
        result = dict(balances)
        for transfer in minimize_transfers([{"user": u, "balance": b} for u, b in balances.items()]):
            result[transfer["from"]] += transfer["amount"]
            result[transfer["to"]] -= transfer["amount"]
        return result

    def test_transfers_settle_everyone(self):
        result = self.settle({"a": Decimal("30"), "b": Decimal("-10"), "c": Decimal("-20")})
        self.assertTrue(all(value == 0 for value in result.values()))

    def test_one_creditor_three_debtors_needs_three_transfers(self):
        balances = [{"user": u, "balance": Decimal(b)} for u, b in [("a", "30"), ("b", "-10"), ("c", "-10"), ("d", "-10")]]
        self.assertEqual(len(minimize_transfers(balances)), 3)

    def test_equal_debt_and_credit_are_paired(self):
        balances = [{"user": u, "balance": Decimal(b)} for u, b in [("a", "7"), ("b", "5"), ("c", "-5"), ("d", "-7")]]
        transfers = minimize_transfers(balances)
        self.assertEqual(len(transfers), 2)
        self.assertIn({"from": "d", "to": "a", "amount": Decimal("7")}, transfers)


class PerformanceTests(WalletTestCase):
    def count_queries(self, url):
        with CaptureQueriesContext(connection) as ctx:
            self.client.get(url)
        return len(ctx.captured_queries)

    def test_wallet_page_has_no_n_plus_one(self):
        """Bonus Think HUGE: the number of queries must not grow with the number of expenses."""
        url = reverse("expenses:wallet", args=[self.wallet.pk])
        self.client.force_login(self.alice)
        self.add_expense("1.00", self.alice)
        self.add_expense("1.00", self.bob)
        few = self.count_queries(url)
        for _ in range(20):
            self.add_expense("1.00", self.alice)
            self.add_expense("1.00", self.bob)
        self.assertEqual(self.count_queries(url), few)
