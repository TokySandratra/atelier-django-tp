from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render


@login_required
def wallet_list(request):
    """List the wallets the current user belongs to."""
    wallets = request.user.wallets.annotate(nb_members=Count("members", distinct=True))
    return render(request, "wallets/list.html", {"wallets": wallets})
