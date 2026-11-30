from django import forms

from .models import Expense


class ExpenseForm(forms.ModelForm):
    """Form to declare an expense: description, amount and payer."""

    class Meta:
        model = Expense
        # TODO Partie 2.1 : lister les champs que l'utilisateur remplit.
        fields = []
