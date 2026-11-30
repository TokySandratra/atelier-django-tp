"""Partie 3 · ORM (agrégations) et API REST.

    python manage.py test expenses.tests.test_partie3
"""

from decimal import Decimal

from expenses.models import Expense
from expenses.services import compute_balances, paid_by_member, wallet_total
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
