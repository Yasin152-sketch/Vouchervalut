from rest_framework import generics
from .models import Voucher
from .serializers import VoucherSerializer
from rest_framework.permissions import AllowAny


class VoucherListAPIView(generics.ListAPIView):
    queryset = Voucher.objects.filter(status="AVAILABLE")
    serializer_class = VoucherSerializer
    permission_classes = [AllowAny]


# Create your views here.
