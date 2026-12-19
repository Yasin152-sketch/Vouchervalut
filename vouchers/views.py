# from rest_framework import generics
# from .models import Voucher
# from .serializers import VoucherSerializer
# from rest_framework.permissions import AllowAny


# class VoucherListAPIView(generics.ListAPIView):
#     queryset = Voucher.objects.filter(status="AVAILABLE")
#     serializer_class = VoucherSerializer
#     permission_classes = [AllowAny]


# # Create your views here.


from rest_framework import generics
from rest_framework.permissions import AllowAny
from .models import Voucher
from .serializers import VoucherSerializer


class VoucherListAPIView(generics.ListAPIView):
    queryset = (
        Voucher.objects.filter(status="AVAILABLE")
        .only(
            "id",
            "brand",
            "title",
            "original_price",
            "sale_price",
            "status",
            "created_at",
        )
        .order_by("-created_at")
    )
    serializer_class = VoucherSerializer
    permission_classes = [AllowAny]
