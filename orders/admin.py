from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from unfold.admin import ModelAdmin
from unfold.decorators import display
from .models import Order, Wallet, IdempotencyLog

# To also give the default user table an 'unfolded' look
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
    search_fields = ("user__username",)
    list_editable = ("balance",)  # You can edit your balance inside a table!


@admin.register(IdempotencyLog)
class IdempotencyLogAdmin(ModelAdmin):
    list_display = ("idempotency_key", "user", "status_code", "created_at")
    list_filter = ("status_code", "created_at")
    search_fields = ("idempotency_key", "user__username")
    readonly_fields = ("idempotency_key", "user", "response_body", "status_code", "created_at")