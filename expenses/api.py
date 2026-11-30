from rest_framework import permissions, serializers, viewsets

from .models import Expense


class ExpenseSerializer(serializers.ModelSerializer):
    """JSON representation of an expense; validates input like a ModelForm."""

    class Meta:
        model = Expense
        fields = ["id", "wallet", "description", "amount", "paid_by", "created_at"]

    def validate(self, attrs):
        """The wallet must be one of the user's wallets, and the payer one of its members."""
        user = self.context["request"].user
        wallet = attrs.get("wallet", getattr(self.instance, "wallet", None))
        paid_by = attrs.get("paid_by", getattr(self.instance, "paid_by", None))
        if not wallet.members.filter(pk=user.pk).exists():
            raise serializers.ValidationError({"wallet": "Vous n'êtes pas membre de ce porte-monnaie."})
        if not wallet.members.filter(pk=paid_by.pk).exists():
            raise serializers.ValidationError({"paid_by": "Le payeur doit être membre du porte-monnaie."})
        return attrs


class IsPayerOrReadOnly(permissions.BasePermission):
    """Everyone may read; only the payer may modify or delete an expense."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return True  # TODO Partie 3 : seul le payeur peut modifier ou supprimer.


class ExpenseViewSet(viewsets.ModelViewSet):
    """CRUD on /api/expenses/, limited to the current user's wallets."""

    serializer_class = ExpenseSerializer
    permission_classes = [permissions.IsAuthenticated, IsPayerOrReadOnly]

    def get_queryset(self):
        return Expense.objects.all()  # TODO Partie 3 : seulement les porte-monnaies de l'utilisateur.
