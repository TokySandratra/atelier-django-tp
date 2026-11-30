from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from wallets.models import Wallet

from .forms import ExpenseForm
from .models import Expense
from .services import compute_balances, minimize_transfers, wallet_total


@login_required
def wallet_detail(request, wallet_id):
    """Show a wallet's expenses and let its members declare a new one."""
    # Only members can see a wallet: anyone else gets a 404.
    wallet = get_object_or_404(Wallet, pk=wallet_id, members=request.user)

    # TODO Partie 2.2 :
    #   1. récupérer les dépenses du porte-monnaie (related_name !) ;
    #   2. créer le formulaire avec request.POST (ou None) et limiter le choix
    #      du payeur aux membres du porte-monnaie ;
    #   3. si le formulaire est envoyé et valide : rattacher la dépense au
    #      porte-monnaie, l'enregistrer, afficher un message et rediriger.
    expenses = []
    form = ExpenseForm()

    balances = compute_balances(wallet)
    context = {
        "wallet": wallet,
        "expenses": expenses,
        "form": form,
        "total": wallet_total(wallet),
        "balances": balances,
        "transfers": minimize_transfers(balances),
    }
    return render(request, "wallets/detail.html", context)


@login_required
def expense_delete(request, expense_id):
    """Delete an expense: POST only, and only by the member who paid it."""
    # TODO Partie 2.4 : retrouver la dépense (dans les porte-monnaies de
    #   l'utilisateur), refuser si ce n'est pas un POST ou si l'utilisateur
    #   n'est pas le payeur (HttpResponseForbidden), sinon supprimer.
    return redirect("wallets:list")
