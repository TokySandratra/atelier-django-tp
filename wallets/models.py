from django.conf import settings
from django.db import models


class Wallet(models.Model):
    """A shared wallet: a group of people who split their expenses."""

    name = models.CharField("nom", max_length=100)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_wallets", verbose_name="créateur"
    )
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through="Membership", related_name="wallets", verbose_name="membres"
    )
    created_at = models.DateTimeField("créé le", auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "porte-monnaie"
        verbose_name_plural = "porte-monnaies"

    def __str__(self):
        return self.name


class Membership(models.Model):
    """Links a user to a wallet they belong to."""

    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["wallet", "user"], name="unique_wallet_member")]

    def __str__(self):
        return f"{self.user} ∈ {self.wallet}"
