"""Business logic of a wallet: totals, balances and settlement.

Every function returns plain Python data so it can be used by the HTML pages,
the REST API and the tests alike.
"""

from decimal import Decimal


def wallet_total(wallet):
    """Return the sum of all the wallet's expenses (Decimal, 0.00 if none)."""
    # TODO Partie 3.1 : une seule requête SQL, avec aggregate() et Sum.
    return Decimal("0.00")


def paid_by_member(wallet):
    """Return {user_id: amount paid} for the wallet, computed by the database."""
    # TODO Partie 3.1 : values() + annotate() + Sum, puis construire le dict.
    return {}


def compute_balances(wallet):
    """Return one dict per member: {"user", "paid", "share", "balance"}.

    share = total / number of members (rounded to the cent),
    balance = paid - share  (> 0: must receive, < 0: must give).
    """
    # TODO Partie 3.2
    return []


def minimize_transfers(balances):
    """Return the transfers settling the balances: [{"from", "to", "amount"}].

    Défi : utiliser le moins de virements possible.
    """
    # TODO Partie 3.4 (défi)
    return []
