from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Expense(models.Model):
    """An expense paid by one member of a wallet."""

    wallet = models.ForeignKey(
        "wallets.Wallet", on_delete=models.CASCADE, related_name="expenses", verbose_name="porte-monnaie"
    )
    description = models.CharField("description", max_length=200)
    # TODO Partie 1 : ajouter le montant (amount) et le payeur (paid_by).
    created_at = models.DateTimeField("créée le", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "dépense"

    def __str__(self):
        return self.description
