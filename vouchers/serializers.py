from rest_framework import serializers
from .models import Voucher


class VoucherSerializer(serializers.ModelSerializer):
    # Buyer ko GET request me nahi dikhega, par POST (create) karte waqt accept karega
    encrypted_code = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = Voucher
        fields = [
            "id",
            "brand",
            "title",
            "original_price",
            "sale_price",
            "encrypted_code",
            "status",
            "created_at",
        ]
