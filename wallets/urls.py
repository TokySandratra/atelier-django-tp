from django.urls import path

from . import views

app_name = "wallets"
urlpatterns = [
    path("wallets/", views.wallet_list, name="list"),
]
