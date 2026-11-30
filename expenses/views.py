from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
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
    expenses = wallet.expenses.all()

    form = ExpenseForm(request.POST or None, initial={"paid_by": request.user})
    if "paid_by" in form.fields:
        form.fields["paid_by"].queryset = wallet.members.all()

    if request.method == "POST" and form.is_valid():
        # TODO Partie 2 : enregistrer la dépense dans ce porte-monnaie,
        #   afficher un message de confirmation, puis rediriger vers cette page.
        pass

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
    expense = get_object_or_404(Expense, pk=expense_id, wallet__members=request.user)
    if request.method != "POST" or expense.paid_by != request.user:
        return HttpResponseForbidden("Seul le payeur peut supprimer cette dépense.")
    expense.delete()
    messages.success(request, f"Dépense « {expense} » supprimée.")
    return redirect("expenses:wallet", wallet_id=expense.wallet_id)
