"""Partie 3 · ORM (agrégations), API REST et défi.

    python manage.py test expenses.tests.test_partie3
"""

from decimal import Decimal

from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from expenses.models import Expense
from expenses.services import compute_balances, minimize_transfers, paid_by_member, wallet_total
from wallets.models import Membership, Wallet

from .base import WalletTestCase


class AggregationTests(WalletTestCase):
    def test_total_of_an_empty_wallet_is_zero(self):
        self.assertEqual(wallet_total(self.wallet), Decimal("0.00"))

    def test_total_uses_a_single_query(self):
        self.add_expense("10.00", self.alice)
        self.add_expense("5.50", self.bob)
        with self.assertNumQueries(1):
            self.assertEqual(wallet_total(self.wallet), Decimal("15.50"))

    def test_total_is_rounded_to_the_cent(self):
        """SQLite adds floating point noise to sums (0.1 + 0.2): round to the cent."""
        self.add_expense("0.10", self.alice)
        self.add_expense("0.20", self.bob)
        self.assertEqual(str(wallet_total(self.wallet)), "0.30")

    def test_paid_by_member(self):
        self.add_expense("10.00", self.alice)
        self.add_expense("5.00", self.alice)
        self.add_expense("7.00", self.bob)
        with self.assertNumQueries(1):
            self.assertEqual(paid_by_member(self.wallet), {self.alice.pk: Decimal("15.00"), self.bob.pk: Decimal("7.00")})


class BalanceTests(WalletTestCase):
    def test_balances(self):
        self.add_expense("30.00", self.alice)
        self.add_expense("10.00", self.bob)
        rows = {row["user"]: row for row in compute_balances(self.wallet)}
        self.assertEqual(rows[self.alice]["paid"], Decimal("30.00"))
        self.assertEqual(rows[self.alice]["share"], Decimal("20.00"))
        self.assertEqual(rows[self.alice]["balance"], Decimal("10.00"))
        self.assertEqual(rows[self.bob]["balance"], Decimal("-10.00"))

    def test_member_who_paid_nothing_is_listed(self):
        self.add_expense("10.00", self.alice)
        rows = {row["user"]: row for row in compute_balances(self.wallet)}
        self.assertEqual(rows[self.bob]["paid"], Decimal("0.00"))
        self.assertEqual(rows[self.bob]["balance"], Decimal("-5.00"))
        self.assertEqual(str(rows[self.alice]["paid"]), "10.00")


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


class ApiTests(WalletTestCase):
    def setUp(self):
        self.mine = self.add_expense("12.00", self.alice, "Courses")
        other = Wallet.objects.create(name="Autre", owner=self.outsider)
        Membership.objects.create(wallet=other, user=self.outsider)
        self.secret = self.add_expense("99.00", self.outsider, "Secret", wallet=other)

    def test_api_requires_login(self):
        self.assertEqual(self.client.get("/api/expenses/").status_code, 403)

    def test_api_lists_only_my_wallets(self):
        self.client.force_login(self.bob)
        data = self.client.get("/api/expenses/").json()
        descriptions = [row["description"] for row in data]
        self.assertEqual(descriptions, ["Courses"])
        self.assertEqual(set(data[0]), {"id", "wallet", "description", "amount", "paid_by", "created_at"})

    def test_api_create(self):
        self.client.force_login(self.bob)
        payload = {"wallet": self.wallet.pk, "description": "Pain", "amount": "2.40", "paid_by": self.bob.pk}
        self.assertEqual(self.client.post("/api/expenses/", payload).status_code, 201)
        self.assertTrue(Expense.objects.filter(description="Pain").exists())

    def test_only_the_payer_can_delete(self):
        self.client.force_login(self.bob)
        self.assertEqual(self.client.delete(f"/api/expenses/{self.mine.pk}/").status_code, 403)
        self.client.force_login(self.alice)
        self.assertEqual(self.client.delete(f"/api/expenses/{self.mine.pk}/").status_code, 204)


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
