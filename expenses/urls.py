from django.urls import path

from . import views

app_name = "expenses"
urlpatterns = [
    path("wallets/<int:wallet_id>/", views.wallet_detail, name="wallet"),
    path("expenses/<int:expense_id>/delete/", views.expense_delete, name="delete"),
]
