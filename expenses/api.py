from rest_framework import permissions, serializers, viewsets

from .models import Expense


class ExpenseSerializer(serializers.ModelSerializer):
    """JSON representation of an expense, with validation."""

    class Meta:
        model = Expense
        # TODO Partie 3.3 : exposer id, wallet, description, amount, paid_by, created_at.
        fields = ["id"]


class IsPayerOrReadOnly(permissions.BasePermission):
    """Everyone may read; only the payer may modify or delete an expense."""

    def has_object_permission(self, request, view, obj):
        # TODO Partie 3.3
        return True


class ExpenseViewSet(viewsets.ModelViewSet):
    """CRUD on /api/expenses/, limited to the current user's wallets."""

    serializer_class = ExpenseSerializer
    permission_classes = [permissions.IsAuthenticated, IsPayerOrReadOnly]

    def get_queryset(self):
        # TODO Partie 3.3 : seulement les dépenses des porte-monnaies de l'utilisateur.
        return Expense.objects.none()
