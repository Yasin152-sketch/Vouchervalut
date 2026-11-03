# from django.contrib import admin
# from .models import Order, IdempotencyLog

# @admin.register(Order)
# class OrderAdmin(admin.ModelAdmin):
#     list_display = ('order_id', 'user', 'voucher', 'amount_paid', 'status', 'created_at')
#     list_filter = ('status', 'created_at')
#     search_fields = ('order_id', 'user__username', 'idempotency_key')
#     readonly_fields = ('created_at',)

# @admin.register(IdempotencyLog)
# class IdempotencyLogAdmin(admin.ModelAdmin):
#     list_display = ('idempotency_key', 'user', 'status_code', 'created_at')
#     search_fields = ('idempotency_key', 'user__username')
#     readonly_fields = ('created_at',)

# # Register your models here.


# from django.contrib import admin
# from .models import Order, IdempotencyLog


# @admin.register(Order)
# class OrderAdmin(admin.ModelAdmin):
#     list_display = (
#         "order_id",
#         "user",
#         "voucher",
#         "amount_paid",
#         "status",
#         "created_at",
#     )
#     list_filter = ("status", "created_at")
#     search_fields = ("order_id", "user__username", "idempotency_key")
#     readonly_fields = ("created_at",)


# @admin.register(IdempotencyLog)
# class IdempotencyLogAdmin(admin.ModelAdmin):
#     list_display = ("idempotency_key", "user", "status_code", "created_at")
#     search_fields = ("idempotency_key", "user__username")
#     readonly_fields = ("created_at",)


# from django.contrib import admin
# from .models import Order, IdempotencyLog, Wallet

# @admin.register(Wallet)
# class WalletAdmin(admin.ModelAdmin):
#     list_display = ('user', 'balance', 'updated_at')
#     search_fields = ('user__username',)

# @admin.register(Order)
# class OrderAdmin(admin.ModelAdmin):
#     list_display = ('order_id', 'user', 'voucher', 'amount_paid', 'status', 'created_at')
#     list_filter = ('status', 'created_at')
#     search_fields = ('order_id', 'user__username', 'idempotency_key')
#     readonly_fields = ('created_at',)

# @admin.register(IdempotencyLog)
# class IdempotencyLogAdmin(admin.ModelAdmin):
#     list_display = ('idempotency_key', 'user', 'status_code', 'created_at')
#     search_fields = ('idempotency_key', 'user__username')
#     readonly_fields = ('created_at',)

# from django.contrib import admin
# from .models import Order, IdempotencyLog, Wallet

# @admin.register(Wallet)
# class WalletAdmin(admin.ModelAdmin):
#     list_display = ('user', 'balance', 'updated_at')
#     search_fields = ('user__username',)

# @admin.register(Order)
# class OrderAdmin(admin.ModelAdmin):
#     list_display = ('order_id', 'user', 'voucher', 'amount_paid', 'status', 'created_at')
#     list_filter = ('status', 'created_at')
#     search_fields = ('order_id', 'user__username', 'idempotency_key')
#     readonly_fields = ('created_at',)

# @admin.register(IdempotencyLog)
# class IdempotencyLogAdmin(admin.ModelAdmin):
#     list_display = ('idempotency_key', 'user', 'status_code', 'created_at')
#     search_fields = ('idempotency_key', 'user__username')
#     readonly_fields = ('created_at',)

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from unfold.admin import ModelAdmin
from unfold.decorators import display
from .models import Order, Wallet, IdempotencyLog

# Default User table ko bhi Unfold look dene ke liye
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
    list_editable = ("balance",)  # Table se hi direct balance edit karne ke liye


@admin.register(IdempotencyLog)
class IdempotencyLogAdmin(ModelAdmin):
    list_display = ("idempotency_key", "user", "status_code", "created_at")
    list_filter = ("status_code", "created_at")
    search_fields = ("idempotency_key", "user__username")
    readonly_fields = ("idempotency_key", "user", "response_body", "status_code", "created_at")