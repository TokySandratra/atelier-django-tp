from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Expense(models.Model):
    """An expense paid by one member of a wallet."""

    # TODO Partie 1.2 : déclarer les champs de la dépense (voir le sujet, section 1.2) :
    #   wallet, description, amount, paid_by, created_at
    # puis une classe Meta (tri du plus récent au plus ancien) et une méthode __str__.
