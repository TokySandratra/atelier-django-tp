from django import forms

from .models import Expense


class ExpenseForm(forms.ModelForm):
    """Form to declare an expense, built from the Expense model."""

    class Meta:
        model = Expense
        fields = []  # TODO Partie 2 : quels champs l'utilisateur remplit-il ?
