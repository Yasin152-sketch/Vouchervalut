# from django.contrib import admin
# from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
# from django.contrib.auth.models import User
# from unfold.admin import ModelAdmin
# from unfold.decorators import display
# from .models import Order, Wallet, IdempotencyLog

# # To also give the default user table an 'unfolded' look
# admin.site.unregister(User)

# @admin.register(User)
# class UserAdmin(BaseUserAdmin, ModelAdmin):
#     pass


# @admin.register(Order)
# class OrderAdmin(ModelAdmin):
#     list_display = (
#         "order_id",
#         "user",
#         "voucher",
#         "amount_paid",
#         "show_order_status",
#         "created_at",
#     )
#     list_filter = ("status", "created_at")
#     search_fields = ("order_id", "user__username", "idempotency_key")
#     readonly_fields = ("order_id", "created_at")

#     @display(
#         description="Status",
#         label={
#             "COMPLETED": "success",
#             "PENDING": "warning",
#             "FAILED": "danger",
#         },
#     )
#     def show_order_status(self, obj):
#         return obj.status


# @admin.register(Wallet)
# class WalletAdmin(ModelAdmin):
#     list_display = ("user", "balance", "updated_at")
#     search_fields = ("user__username",)
#     list_editable = ("balance",)  # You can edit your balance inside a table!


# @admin.register(IdempotencyLog)
# class IdempotencyLogAdmin(ModelAdmin):
#     list_display = ("idempotency_key", "user", "status_code", "created_at")
#     list_filter = ("status_code", "created_at")
#     search_fields = ("idempotency_key", "user__username")
#     readonly_fields = ("idempotency_key", "user", "response_body", "status_code", "created_at")


from decimal import Decimal

from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.db import transaction
from unfold.admin import ModelAdmin
from unfold.decorators import display

from .models import IdempotencyLog, Order, Wallet

# Unfold styling for default User model
admin.site.unregister(User)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    pass


@admin.register(Order)
class OrderAdmin(ModelAdmin):
    list_display = (
        "order_id",
        "user",
        "voucher",
        "amount_paid",
        "show_order_status",
        "created_at",
    )
    list_filter = ("status", "created_at")
    search_fields = ("order_id", "user__username", "idempotency_key")
    readonly_fields = ("order_id", "created_at")

    @display(
        description="Status",
        label={
            "COMPLETED": "success",
            "PENDING": "warning",
            "FAILED": "danger",
        },
    )
    def show_order_status(self, obj):
        return obj.status


@admin.register(Wallet)
class WalletAdmin(ModelAdmin):
    list_display = ("user", "balance", "updated_at")
    list_display_links = ("user",)
    list_editable = ("balance",)
    search_fields = ("user__username", "user__email")
    readonly_fields = ("created_at", "updated_at")
    actions = ("upgrade_balance_1000", "upgrade_balance_5000")

    def has_change_permission(self, request, obj=None):
        return bool(
            request.user.is_active
            and (request.user.is_staff or request.user.is_superuser)
        )

    @admin.action(description="Upgrade selected wallets by +₹1,000")
    def upgrade_balance_1000(self, request, queryset):
        self._bulk_upgrade(request, queryset, Decimal("1000.00"))

    @admin.action(description="Upgrade selected wallets by +₹5,000")
    def upgrade_balance_5000(self, request, queryset):
        self._bulk_upgrade(request, queryset, Decimal("5000.00"))

    def _bulk_upgrade(self, request, queryset, amount: Decimal):
        updated_count = 0
        with transaction.atomic():
            for wallet in queryset.select_for_update():
                wallet.balance += amount
                wallet.save()  # Triggers post_save signal to sync UserWallet
                updated_count += 1
        self.message_user(
            request,
            f"Successfully upgraded {updated_count} wallet(s) by +₹{amount}.",
            level=messages.SUCCESS,
        )


@admin.register(IdempotencyLog)
class IdempotencyLogAdmin(ModelAdmin):
    list_display = ("idempotency_key", "user", "status_code", "created_at")
    list_filter = ("status_code", "created_at")
    search_fields = ("idempotency_key", "user__username")
    readonly_fields = (
        "idempotency_key",
        "user",
        "response_body",
        "status_code",
        "created_at",
    )
