# from rest_framework import serializers
# from .models import Voucher


# class VoucherSerializer(serializers.ModelSerializer):
#     # The buyer won't see it in a GET request, but it will be accepted during a POST (create) operation.
#     encrypted_code = serializers.CharField(write_only=True, required=False)

#     class Meta:
#         model = Voucher
#         fields = [
#             "id",
#             "brand",
#             "title",
#             "original_price",
#             "sale_price",
#             "encrypted_code",
#             "status",
#             "created_at",
#         ]

from rest_framework import serializers
from .models import Voucher


class VoucherSerializer(serializers.ModelSerializer):
    # Hidden on GET responses (so .only() never triggers an extra DB query), accepted on POST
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
        read_only_fields = ["id", "created_at"]
