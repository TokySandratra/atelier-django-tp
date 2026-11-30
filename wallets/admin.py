from django.contrib import admin

from .models import Membership, Wallet


class MembershipInline(admin.TabularInline):
    """Edit the members of a wallet directly on the wallet page."""

    model = Membership
    extra = 1


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    """Example to follow for the Expense admin (part 1)."""

    list_display = ("name", "owner", "created_at")
    search_fields = ("name",)
    inlines = [MembershipInline]
