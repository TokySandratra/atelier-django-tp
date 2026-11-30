"""Partie 1 · modèle, migrations et admin.

    python manage.py test expenses.tests.test_partie1
"""

from datetime import timedelta
from decimal import Decimal

from django.contrib import admin
from django.db import models
from django.utils import timezone

from expenses.models import Expense

from .base import WalletTestCase


class ExpenseModelTests(WalletTestCase):
    def field(self, name):
        return Expense._meta.get_field(name)

    def test_fields_have_the_right_types(self):
        self.assertIsInstance(self.field("wallet"), models.ForeignKey)
        self.assertIsInstance(self.field("description"), models.CharField)
        self.assertIsInstance(self.field("amount"), models.DecimalField)
        self.assertIsInstance(self.field("paid_by"), models.ForeignKey)
        self.assertIsInstance(self.field("created_at"), models.DateTimeField)

    def test_amount_is_a_decimal_with_two_decimal_places(self):
        self.assertEqual(self.field("amount").decimal_places, 2)

    def test_related_name_gives_wallet_expenses(self):
        expense = self.add_expense("12.50", self.alice)
        self.assertEqual(list(self.wallet.expenses.all()), [expense])
        self.assertEqual(expense.amount, Decimal("12.50"))

    def test_deleting_a_wallet_deletes_its_expenses(self):
        self.add_expense("10.00", self.alice)
        self.wallet.delete()
        self.assertFalse(Expense.objects.exists())

    def test_newest_expense_comes_first(self):
        old = self.add_expense("1.00", self.alice, "ancienne")
        Expense.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=1))
        self.add_expense("2.00", self.alice, "récente")
        self.assertEqual(Expense.objects.first().description, "récente")

    def test_str_is_the_description(self):
        self.assertEqual(str(self.add_expense("3.00", self.bob, "Pizza")), "Pizza")


class ExpenseAdminTests(WalletTestCase):
    def test_expense_is_registered_in_admin(self):
        self.assertIn(Expense, admin.site._registry)

    def test_admin_shows_amount_and_filters_by_wallet(self):
        model_admin = admin.site._registry[Expense]
        self.assertIn("amount", model_admin.list_display)
        self.assertIn("wallet", model_admin.list_filter)
        self.assertIn("description", model_admin.search_fields)
