"""Fill the database with demo users, wallets and expenses.

    python manage.py seed              # demo data (idempotent)
    python manage.py seed --huge 100000  # + a giant wallet ("Think HUGE")
"""

import random
import time
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from wallets.models import Membership, Wallet

PASSWORD = "motdepasse123"
USERS = [("demo", "Démo", "Compte"), ("alice", "Alice", "Martin"), ("bob", "Bob", "Durand"), ("carol", "Carol", "Petit")]
PROMO_EXPENSES = [
    ("Pizzas soirée d'intégration", "86.40", "demo"), ("Location salle", "150.00", "alice"),
    ("Boissons", "42.75", "bob"), ("Impression des affiches", "18.90", "carol"),
    ("Goûter TP", "23.10", "demo"), ("Billets de train Lille-Paris", "96.00", "alice"),
    ("Musée", "48.00", "bob"), ("Restaurant", "132.60", "demo"),
    ("Taxi retour", "27.50", "carol"), ("Petit-déjeuner", "31.20", "alice"),
    ("Cadeau du prof", "40.00", "bob"), ("Gobelets réutilisables", "12.40", "demo"),
]
WEEKEND_EXPENSES = [("Courses", "64.30", "demo"), ("Essence", "55.00", "alice"), ("Crêpes", "21.80", "alice")]


def expense_model():
    """Return the Expense model once part 1 is done, or None before that."""
    from expenses.models import Expense

    fields = {field.name for field in Expense._meta.get_fields()}
    return Expense if {"wallet", "description", "amount", "paid_by"} <= fields else None


class Command(BaseCommand):
    help = "Crée les comptes, porte-monnaies et dépenses de démonstration."

    def add_arguments(self, parser):
        parser.add_argument("--huge", type=int, default=0, help="nombre de dépenses du porte-monnaie géant")

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        users = {}
        for username, first, last in USERS:
            user, created = User.objects.get_or_create(
                username=username, defaults={"first_name": first, "last_name": last, "email": f"{username}@test.fr"}
            )
            if created:
                user.set_password(PASSWORD)
                user.save()
            users[username] = user

        promo = self.wallet("Promo-MIAGE", users["demo"], users.values())
        weekend = self.wallet("Week-end à la mer", users["demo"], [users["demo"], users["alice"]])
        self.stdout.write(self.style.SUCCESS(f"Comptes : demo, alice, bob, carol (mot de passe : {PASSWORD})"))

        Expense = expense_model()
        if Expense is None:
            self.stdout.write(self.style.WARNING(
                "Le modèle Expense n'est pas encore terminé (partie 1) : aucune dépense créée. "
                "Relancez `python manage.py seed` après la migration."
            ))
            return
        for wallet, rows in ((promo, PROMO_EXPENSES), (weekend, WEEKEND_EXPENSES)):
            if not wallet.expenses.exists():
                Expense.objects.bulk_create(
                    Expense(wallet=wallet, description=d, amount=Decimal(a), paid_by=users[u]) for d, a, u in rows
                )
        self.stdout.write(self.style.SUCCESS(f"{Expense.objects.count()} dépenses en base."))

        if options["huge"]:
            self.huge(Expense, users, options["huge"])

    def wallet(self, name, owner, members):
        wallet, _ = Wallet.objects.get_or_create(name=name, defaults={"owner": owner})
        for user in members:
            Membership.objects.get_or_create(wallet=wallet, user=user)
        return wallet

    def huge(self, Expense, users, count):
        """Create a giant wallet with `count` expenses, inserted in batches."""
        wallet = self.wallet("Porte-monnaie géant", users["demo"], users.values())
        payers = list(users.values())
        start = time.perf_counter()
        Expense.objects.bulk_create(
            (
                Expense(
                    wallet=wallet,
                    description=f"Dépense n°{i}",
                    amount=Decimal(random.randint(100, 20000)) / 100,
                    paid_by=random.choice(payers),
                )
                for i in range(count)
            ),
            batch_size=5000,
        )
        elapsed = time.perf_counter() - start
        self.stdout.write(self.style.SUCCESS(f"{count} dépenses insérées en {elapsed:.1f} s (bulk_create)."))
