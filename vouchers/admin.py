# from django.contrib import admin
# from .models import Voucher


# @admin.register(Voucher)
# class VoucherAdmin(admin.ModelAdmin):
#     list_display = (
#         "brand",
#         "title",
#         "sale_price",
#         "status",
#         "claimed_by",
#         "created_at",
#     )
#     list_filter = ("status", "brand")
#     search_fields = ("brand", "title")


# # Register your models here.
from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.decorators import display
from .models import Voucher


@admin.register(Voucher)
class VoucherAdmin(ModelAdmin):
    list_display = (
        "brand",
        "title",
        "original_price",
        "sale_price",
        "show_status_badge",
        "claimed_by",
        "created_at",
    )
    list_filter = ("status", "brand", "created_at")
    search_fields = ("brand", "title", "claimed_by__username")
    readonly_fields = ("claimed_at", "created_at")
    list_per_page = 20

    # Status ke liye colorful animated badge
    @display(
        description="Status",
        ordering="status",
        label={
            "AVAILABLE": "success",  # Green badge
            "RESERVED": "warning",  # Yellow badge
            "CLAIMED": "danger",  # Red badge
        },
    )
    def show_status_badge(self, obj):
        return obj.status
