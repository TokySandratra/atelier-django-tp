"""Partie 2 · vues, templates, formulaires et authentification.

    python manage.py test expenses.tests.test_partie2
"""

from django.urls import reverse

from expenses.forms import ExpenseForm
from expenses.models import Expense

from .base import WalletTestCase


class ExpenseFormTests(WalletTestCase):
    def test_form_fields(self):
        self.assertEqual(list(ExpenseForm().fields), ["description", "amount", "paid_by"])

    def test_negative_amount_is_rejected(self):
        form = ExpenseForm({"description": "Erreur", "amount": "-5", "paid_by": self.alice.pk})
        self.assertFalse(form.is_valid())
        self.assertIn("amount", form.errors)


class WalletPageTests(WalletTestCase):
    def setUp(self):
        self.url = reverse("expenses:wallet", args=[self.wallet.pk])

    def test_anonymous_user_is_sent_to_login(self):
        self.assertRedirects(self.client.get(self.url), f"{reverse('login')}?next={self.url}")

    def test_non_member_gets_404(self):
        self.client.force_login(self.outsider)
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_page_lists_the_expenses(self):
        self.add_expense("42.00", self.bob, "Restaurant")
        self.client.force_login(self.alice)
        response = self.client.get(self.url)
        self.assertContains(response, "Restaurant")
        self.assertContains(response, "42")

    def test_page_shows_a_form_protected_by_csrf(self):
        self.client.force_login(self.alice)
        response = self.client.get(self.url)
        self.assertContains(response, 'name="description"')
        self.assertContains(response, "csrfmiddlewaretoken")

    def test_payer_choices_are_limited_to_members(self):
        self.client.force_login(self.alice)
        payers = self.client.get(self.url).context["form"].fields["paid_by"].queryset
        self.assertCountEqual(payers, [self.alice, self.bob])

    def test_posting_a_valid_form_creates_the_expense_and_redirects(self):
        self.client.force_login(self.alice)
        response = self.client.post(self.url, {"description": "Café", "amount": "12.50", "paid_by": self.bob.pk})
        self.assertRedirects(response, self.url)
        expense = Expense.objects.get()
        self.assertEqual((expense.wallet, expense.paid_by, str(expense.amount)), (self.wallet, self.bob, "12.50"))

    def test_posting_an_invalid_form_shows_errors_without_saving(self):
        self.client.force_login(self.alice)
        response = self.client.post(self.url, {"description": "", "amount": "0", "paid_by": self.alice.pk})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertFalse(Expense.objects.exists())


class ExpenseDeleteTests(WalletTestCase):
    def setUp(self):
        self.expense = self.add_expense("20.00", self.bob, "Taxi")
        self.url = reverse("expenses:delete", args=[self.expense.pk])

    def test_payer_can_delete(self):
        self.client.force_login(self.bob)
        self.client.post(self.url)
        self.assertFalse(Expense.objects.exists())

    def test_other_member_is_forbidden(self):
        self.client.force_login(self.alice)
        self.assertEqual(self.client.post(self.url).status_code, 403)
        self.assertTrue(Expense.objects.exists())

    def test_get_does_not_delete(self):
        self.client.force_login(self.bob)
        self.client.get(self.url)
        self.assertTrue(Expense.objects.exists())

    def test_non_member_gets_404(self):
        self.client.force_login(self.outsider)
        self.assertEqual(self.client.post(self.url).status_code, 404)
