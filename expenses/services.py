"""Business logic of a wallet: totals, balances and settlement.

These functions return plain Python data, so the HTML pages, the REST API
and the tests all reuse them.
"""

from decimal import Decimal

from django.db.models import Sum

CENT = Decimal("0.01")


def wallet_total(wallet):
    """Return the sum of the wallet's expenses, computed by the database."""
    total = None  # TODO Partie 3 : faire calculer la somme par la base (aggregate + Sum).
    # SQLite sums decimals as floats (0.1 + 0.2 = 0.30000000000000004): round to the cent.
    return (total or Decimal("0")).quantize(CENT)


def paid_by_member(wallet):
    """Return {user_id: amount paid} for the wallet, computed by the database."""
    rows = []  # TODO Partie 3 : une somme par payeur (values + annotate + Sum).
    return {row["paid_by"]: row["paid"].quantize(CENT) for row in rows}


def compute_balances(wallet):
    """Return one dict per member: {"user", "paid", "share", "balance"}.

    share = total / number of members; balance = paid - share
    (> 0: must receive money, < 0: must give money).
    """
    members = list(wallet.members.order_by("id"))
    if not members:
        return []
    share = (wallet_total(wallet) / len(members)).quantize(CENT)
    paid = paid_by_member(wallet)
    balances = []
    for member in members:
        member_paid = paid.get(member.id, Decimal("0.00"))
        balances.append({"user": member, "paid": member_paid, "share": share, "balance": member_paid - share})
    return balances


def minimize_transfers(balances):
    """Return the transfers that settle the balances: [{"from", "to", "amount"}].

    Bonus de la partie 3 : utiliser le moins de virements possible.
    """
    return []
