# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework.permissions import IsAuthenticated

# # class OrderHealthCheckView(APIView):
# #     def get(self, request):
# #         return Response({"message": "Orders API module is ready"})


# # # Create your views here.


# class OrderHealthCheckView(APIView):
#     # Sirf valid JWT token wale user ko access milega
#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         return Response(
#             {
#                 "message": f"Hello {request.user.username}, you are authenticated!",
#                 "user_id": request.user.id,
#             }
#         )


# import uuid
# from decimal import Decimal
# from django.db import transaction
# from django.utils import timezone
# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from rest_framework.permissions import IsAuthenticated

# from vouchers.models import Voucher
# from vouchers.crypto_utils import decrypt_voucher_code
# from .models import Order, IdempotencyLog, Wallet


# class WalletDetailView(APIView):
#     """
#     User ka fake balance check aur top-up karne ka endpoint
#     """

#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         wallet, _ = Wallet.objects.get_or_create(
#             user=request.user, defaults={"balance": 5000.00}
#         )
#         return Response(
#             {
#                 "username": request.user.username,
#                 "wallet_balance": str(wallet.balance),
#                 "currency": "INR (Test Fake Money)",
#             }
#         )

#     def post(self, request):
#         add_amount = Decimal(request.data.get("amount", 1000.00))
#         wallet, _ = Wallet.objects.get_or_create(
#             user=request.user, defaults={"balance": 5000.00}
#         )
#         wallet.balance += add_amount
#         wallet.save()
#         return Response(
#             {
#                 "message": f"Successfully credited ₹{add_amount} fake money!",
#                 "new_balance": str(wallet.balance),
#             }
#         )


# class VoucherCheckoutView(APIView):
#     """
#     Atomic Checkout: Concurrency Lock + Wallet Deduction + Decryption
#     """

#     permission_classes = [IsAuthenticated]

#     def post(self, request):
#         voucher_id = request.data.get("voucher_id")
#         idempotency_key = request.headers.get("X-Idempotency-Key") or request.data.get(
#             "idempotency_key"
#         )

#         if not voucher_id:
#             return Response(
#                 {"error": "voucher_id is required."}, status=status.HTTP_400_BAD_REQUEST
#             )

#         # 1. Idempotency Check (Duplicate double-click prevention)
#         if idempotency_key:
#             existing_log = IdempotencyLog.objects.filter(
#                 idempotency_key=idempotency_key
#             ).first()
#             if existing_log:
#                 return Response(
#                     existing_log.response_body, status=existing_log.status_code
#                 )

#         try:
#             with transaction.atomic():
#                 # 2. Concurrency Lock: Database row-level lock lagana
#                 voucher = (
#                     Voucher.objects.select_for_update()
#                     .filter(id=voucher_id, status="AVAILABLE")
#                     .first()
#                 )
#                 if not voucher:
#                     return Response(
#                         {"error": "Voucher is out of stock or already claimed."},
#                         status=status.HTTP_409_CONFLICT,
#                     )

#                 wallet, _ = Wallet.objects.select_for_update().get_or_create(
#                     user=request.user, defaults={"balance": 5000.00}
#                 )

#                 # 3. Wallet Balance Check
#                 if wallet.balance < voucher.sale_price:
#                     return Response(
#                         {
#                             "error": "Insufficient fake wallet balance.",
#                             "current_balance": str(wallet.balance),
#                             "voucher_price": str(voucher.sale_price),
#                         },
#                         status=status.HTTP_400_BAD_REQUEST,
#                     )

#                 # 4. Deduct Fake Money
#                 wallet.balance -= voucher.sale_price
#                 wallet.save()

#                 # 5. Decrypt Voucher Code (AES-256)
#                 plain_code = decrypt_voucher_code(voucher.encrypted_code)

#                 # 6. Update Voucher Status
#                 voucher.status = "CLAIMED"
#                 voucher.claimed_by = request.user
#                 voucher.claimed_at = timezone.now()
#                 voucher.save()

#                 # 7. Create Order Record
#                 order = Order.objects.create(
#                     order_id=f"ORD-{uuid.uuid4().hex[:10].upper()}",
#                     user=request.user,
#                     voucher=voucher,
#                     amount_paid=voucher.sale_price,
#                     status="COMPLETED",
#                     idempotency_key=idempotency_key or str(uuid.uuid4()),
#                 )

#                 response_data = {
#                     "order_id": order.order_id,
#                     "status": "COMPLETED",
#                     "payment_method": "In-App Fake Wallet",
#                     "brand": voucher.brand,
#                     "title": voucher.title,
#                     "amount_deducted": str(voucher.sale_price),
#                     "remaining_wallet_balance": str(wallet.balance),
#                     "revealed_voucher_code": plain_code,
#                     "claimed_at": voucher.claimed_at.isoformat(),
#                 }

#                 # 8. Cache response for idempotency
#                 if idempotency_key:
#                     IdempotencyLog.objects.create(
#                         idempotency_key=idempotency_key,
#                         user=request.user,
#                         response_body=response_data,
#                         status_code=status.HTTP_201_CREATED,
#                     )

#                 return Response(response_data, status=status.HTTP_201_CREATED)

#         except Exception as e:
#             return Response(
#                 {"error": f"Transaction failed: {str(e)}"},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             )

# import uuid
# from decimal import Decimal
# from django.db import transaction
# from django.utils import timezone
# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from rest_framework.permissions import IsAuthenticated

# from vouchers.models import Voucher
# from vouchers.crypto_utils import decrypt_voucher_code
# from .models import Order, IdempotencyLog, Wallet


# class OrderHealthCheckView(APIView):
#     """
#     JWT authentication verify karne ke liye health check
#     """

#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         return Response(
#             {
#                 "message": f"Hello {request.user.username}, you are authenticated!",
#                 "user_id": request.user.id,
#             }
#         )


# class WalletDetailView(APIView):
#     """
#     User ka fake wallet balance check aur recharge karne ka endpoint
#     """

#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         wallet, _ = Wallet.objects.get_or_create(
#             user=request.user, defaults={"balance": 5000.00}
#         )
#         return Response(
#             {
#                 "username": request.user.username,
#                 "wallet_balance": str(wallet.balance),
#                 "currency": "INR (Test Fake Money)",
#             }
#         )

#     def post(self, request):
#         add_amount = Decimal(request.data.get("amount", 1000.00))
#         wallet, _ = Wallet.objects.get_or_create(
#             user=request.user, defaults={"balance": 5000.00}
#         )
#         wallet.balance += add_amount
#         wallet.save()
#         return Response(
#             {
#                 "message": f"Successfully credited ₹{add_amount} fake money!",
#                 "new_balance": str(wallet.balance),
#             }
#         )


# class VoucherCheckoutView(APIView):
#     """
#     Atomic Checkout: Concurrency Lock + Fake Wallet Deduction + AES-256 Decryption
#     """

#     permission_classes = [IsAuthenticated]

#     def post(self, request):
#         voucher_id = request.data.get("voucher_id")
#         idempotency_key = request.headers.get("X-Idempotency-Key") or request.data.get(
#             "idempotency_key"
#         )

#         if not voucher_id:
#             return Response(
#                 {"error": "voucher_id is required."}, status=status.HTTP_400_BAD_REQUEST
#             )

#         # 1. Idempotency Check (Duplicate order prevention)
#         if idempotency_key:
#             existing_log = IdempotencyLog.objects.filter(
#                 idempotency_key=idempotency_key
#             ).first()
#             if existing_log:
#                 return Response(
#                     existing_log.response_body, status=existing_log.status_code
#                 )

#         try:
#             with transaction.atomic():
#                 # 2. Concurrency Lock: Database row par digital taala
#                 voucher = (
#                     Voucher.objects.select_for_update()
#                     .filter(id=voucher_id, status="AVAILABLE")
#                     .first()
#                 )
#                 if not voucher:
#                     return Response(
#                         {"error": "Voucher is out of stock or already claimed."},
#                         status=status.HTTP_409_CONFLICT,
#                     )

#                 wallet, _ = Wallet.objects.select_for_update().get_or_create(
#                     user=request.user, defaults={"balance": 5000.00}
#                 )

#                 # 3. Balance Check
#                 if wallet.balance < voucher.sale_price:
#                     return Response(
#                         {
#                             "error": "Insufficient fake wallet balance.",
#                             "current_balance": str(wallet.balance),
#                             "voucher_price": str(voucher.sale_price),
#                         },
#                         status=status.HTTP_400_BAD_REQUEST,
#                     )

#                 # 4. Wallet Deduct
#                 wallet.balance -= voucher.sale_price
#                 wallet.save()

#                 # 5. Voucher Code Decrypt (AES-256)
#                 plain_code = decrypt_voucher_code(voucher.encrypted_code)

#                 # 6. Status Update
#                 voucher.status = "CLAIMED"
#                 voucher.claimed_by = request.user
#                 voucher.claimed_at = timezone.now()
#                 voucher.save()

#                 # 7. Order Create
#                 generated_order_id = f"ORD-{uuid.uuid4().hex[:10].upper()}"
#                 order = Order.objects.create(
#                     order_id=generated_order_id,
#                     user=request.user,
#                     voucher=voucher,
#                     amount_paid=voucher.sale_price,
#                     status="COMPLETED",
#                     idempotency_key=idempotency_key or str(uuid.uuid4()),
#                 )

#                 # 8. Success Response
#                 response_data = {
#                     "order_id": order.order_id,
#                     "status": "COMPLETED",
#                     "payment_method": "In-App Fake Wallet",
#                     "brand": voucher.brand,
#                     "title": voucher.title,
#                     "amount_deducted": str(voucher.sale_price),
#                     "remaining_wallet_balance": str(wallet.balance),
#                     "revealed_voucher_code": plain_code,
#                     "claimed_at": voucher.claimed_at.isoformat(),
#                 }

#                 if idempotency_key:
#                     IdempotencyLog.objects.create(
#                         idempotency_key=idempotency_key,
#                         user=request.user,
#                         response_body=response_data,
#                         status_code=status.HTTP_201_CREATED,
#                     )

#                 return Response(response_data, status=status.HTTP_201_CREATED)

#         except Exception as e:
#             import traceback

#             traceback.print_exc()  # Ab server terminal me poori error detail dikhegi
#             error_message = (
#                 f"{type(e).__name__}: {str(e)}" if str(e) else type(e).__name__
#             )
#             return Response(
#                 {"error": f"Transaction failed: {error_message}"},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR,
# #             )
import random
import uuid
from decimal import Decimal
import requests

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from vouchers.crypto_utils import decrypt_voucher_code
from vouchers.models import Voucher

from .models import IdempotencyLog, Order, PhoneOTP, UserWallet, Wallet
from .throttles import CheckoutRateThrottle

# Local models aur utilities verify kar lein:
# from .models import Voucher, Order, Wallet, UserWallet, PhoneOTP, IdempotencyLog
# from .throttles import CheckoutRateThrottle
# from .utils import decrypt_voucher_code


# ==========================================
# HELPER FUNCTIONS
# ==========================================


def safe_decrypt_code(raw_code: str) -> str:
    """
    Safely decrypts voucher code without crashing atomic transactions.
    Handles plain text, byte-string wrappers, or key mismatches gracefully.
    """
    if not raw_code:
        return "VOUCHER-CODE"

    cleaned_code = str(raw_code).strip()
    if (cleaned_code.startswith("b'") and cleaned_code.endswith("'")) or (
        cleaned_code.startswith('b"') and cleaned_code.endswith('"')
    ):
        cleaned_code = cleaned_code[2:-1]

    try:
        return decrypt_voucher_code(cleaned_code)
    except Exception:
        # Plain text ya invalid key hone par raw code return karega
        return cleaned_code


def send_email_otp(recipient_email, otp_code):
    """
    Bulletproof Email Dispatcher:
    Agar Gmail SMTP chal gaya toh mail jayega,
    nahi toh terminal me code print kar dega aur app ko crash nahi hone dega.
    """
    subject = "VoucherVault — Your 2FA Security Code"
    message = (
        f"Hello,\n\n"
        f"Your 6-digit secure authentication code is: {otp_code}\n\n"
        f"This code will expire in 5 minutes. Do not share it with anyone.\n\n"
        f"Regards,\n"
        f"VoucherVault Security Engine"
    )
    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "admin@vouchervault.dev")

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=[recipient_email],
            fail_silently=False,
        )
        print(f"\n[GMAIL SMTP SUCCESS] Email successfully sent to {recipient_email}\n")
        return True
    except Exception as e:
        print(f"\n=======================================================")
        print(f" [SMTP BLOCKED/FAILED]: {e}")
        print(f" [FALLBACK TERMINAL OTP] Email: {recipient_email}")
        print(f" SECURE 2FA VERIFICATION CODE: >>> {otp_code} <<<")
        print(f"=======================================================\n")
        return True


def send_real_sms(phone_number, otp_code):
    """
    Fast2SMS API Sender ya Terminal Console Fallback
    """
    api_key = getattr(settings, "FAST2SMS_API_KEY", None)

    if api_key:
        url = "https://www.fast2sms.com/dev/bulkV2"
        payload = {
            "variables_values": otp_code,
            "route": "otp",
            "numbers": str(phone_number)[-10:],
        }
        headers = {"authorization": api_key}
        try:
            res = requests.post(url, data=payload, headers=headers, timeout=5)
            return res.json()
        except Exception as e:
            print("SMS Gateway Error:", e)

    # Console fallback
    print(f"\n=======================================================")
    print(f" [VOUCHERVAULT SMS GATEWAY] Real SMS to +91-{str(phone_number)[-10:]}")
    print(f" SECURE 2FA VERIFICATION OTP: >>> {otp_code} <<<")
    print(f"=======================================================\n")
    return {"return": True, "message": "Printed to console"}


# ==========================================
# AUTHENTICATION VIEWS
# ==========================================


@method_decorator(csrf_exempt, name="dispatch")
class SendPhoneOTPView(APIView):
    authentication_classes = []  # CSRF bypass
    permission_classes = [AllowAny]

    def post(self, request):
        # Frontend se aaya dynamic email/phone read karein
        email_or_phone = request.data.get("email") or request.data.get("phone") or ""
        email_clean = str(email_or_phone).strip().lower()

        if not email_clean or "@" not in email_clean:
            return Response(
                {"error": "Kripya valid email address enter karein."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 6-digit random code
        otp_code = str(random.randint(100000, 999999))

        # Database me store karein
        PhoneOTP.objects.filter(phone=email_clean).delete()
        PhoneOTP.objects.create(phone=email_clean, otp=otp_code)

        # Email dispatch logic
        try:
            subject = "VoucherVault — Your 2FA Security Code"
            message = (
                f"Hello,\n\n"
                f"Your 6-digit secure authentication code is: {otp_code}\n\n"
                f"This code will expire in 5 minutes. Do not share it with anyone.\n\n"
                f"Regards,\n"
                f"VoucherVault Security Engine"
            )
            from_email = getattr(
                settings,
                "DEFAULT_FROM_EMAIL",
                getattr(settings, "EMAIL_HOST_USER", "noreply@vouchervault.dev"),
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=from_email,
                recipient_list=[email_clean],  # Dynamic target email
                fail_silently=False,
            )
            print(
                f"\n[GMAIL SMTP SUCCESS] OTP {otp_code} dispatched to target: {email_clean}\n"
            )
        except Exception as smtp_err:
            print(f"\n[SMTP ERROR]: {smtp_err}")
            print(f"[FALLBACK LOG] Target: {email_clean} | CODE: >>> {otp_code} <<<\n")

        return Response(
            {
                "status": "success",
                "message": f"Verification code sent to {email_clean}",
                "email": email_clean,
            },
            status=status.HTTP_200_OK,
        )


@method_decorator(csrf_exempt, name="dispatch")
class VerifyPhoneOTPView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            email_or_phone = (
                request.data.get("email") or request.data.get("phone") or ""
            )
            otp = request.data.get("otp")

            if not email_or_phone or not otp:
                return Response(
                    {"error": "Email aur OTP dono zaroori hain."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            email_clean = str(email_or_phone).strip().lower()
            record = (
                PhoneOTP.objects.filter(phone=email_clean, is_verified=False)
                .order_by("-created_at")
                .first()
            )

            if not record:
                return Response(
                    {"error": "Koi active OTP nahi mila. Pehle OTP request karein."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if record.is_expired():
                return Response(
                    {
                        "error": "OTP expire ho chuka hai (5 min limit). Naya code mangwayein."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if record.otp != str(otp).strip():
                return Response(
                    {"error": "Galat verification code! Sahi 6-digit code daalein."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            record.is_verified = True
            record.save()

            username = email_clean.split("@")[0]
            user, created = User.objects.get_or_create(
                username=username, defaults={"email": email_clean}
            )

            # UserWallet aur Wallet dono ko sync rakhein
            user_wallet, _ = UserWallet.objects.get_or_create(user=user)
            if created or user_wallet.balance == 0:
                user_wallet.balance = 5000.00
                user_wallet.save()

            wallet, _ = Wallet.objects.get_or_create(
                user=user, defaults={"balance": 5000.00}
            )

            refresh = RefreshToken.for_user(user)

            return Response(
                {
                    "status": "success",
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                    "username": user.username,
                    "wallet_balance": str(wallet.balance),
                    "is_new_user": created,
                },
                status=status.HTTP_200_OK,
            )

        except Exception as e:
            return Response(
                {"error": f"Verification Error: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


@method_decorator(csrf_exempt, name="dispatch")
class SocialQuickEnrollView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request, provider):
        try:
            username = f"user_{provider}"
            email = f"{username}@vouchervault.dev"

            user, created = User.objects.get_or_create(
                username=username, defaults={"email": email}
            )

            user_wallet, _ = UserWallet.objects.get_or_create(user=user)
            if created or user_wallet.balance == 0:
                user_wallet.balance = 5000.00
                user_wallet.save()

            wallet, _ = Wallet.objects.get_or_create(
                user=user, defaults={"balance": 5000.00}
            )

            refresh = RefreshToken.for_user(user)
            return Response(
                {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                    "username": user.username,
                    "wallet_balance": str(wallet.balance),
                    "enrolled_new_user": created,
                },
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            return Response(
                {"error": f"Social Login Error: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# ==========================================
# WALLET & ORDER VIEWS
# ==========================================


class OrderHealthCheckView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(
            {
                "message": f"Hello {request.user.username}, you are authenticated!",
                "user_id": request.user.id,
                "username": request.user.username,
                "status": "ONLINE & AUTHENTICATED",
            }
        )


class WalletDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        wallet, _ = Wallet.objects.get_or_create(
            user=request.user, defaults={"balance": 5000.00}
        )
        return Response(
            {
                "username": request.user.username,
                "wallet_balance": str(wallet.balance),
                "currency": "INR (Test Fake Money)",
                "updated_at": wallet.updated_at.isoformat(),
            }
        )

    def post(self, request):
        try:
            add_amount = Decimal(str(request.data.get("amount", 1000.00)))
            wallet, _ = Wallet.objects.get_or_create(
                user=request.user, defaults={"balance": 5000.00}
            )
            wallet.balance += add_amount
            wallet.save()

            # UserWallet ko bhi sync mein rakhein
            user_wallet, _ = UserWallet.objects.get_or_create(user=request.user)
            user_wallet.balance = wallet.balance
            user_wallet.save()

            return Response(
                {
                    "message": f"Successfully credited ₹{add_amount} fake money!",
                    "new_balance": str(wallet.balance),
                }
            )
        except Exception as e:
            return Response(
                {"error": f"Wallet top-up failed: {str(e)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )


class MyOrdersHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        orders = (
            Order.objects.filter(user=request.user)
            .select_related("voucher")
            .order_by("-created_at")
        )
        history_data = []
        for order in orders:
            plain_code = safe_decrypt_code(order.voucher.encrypted_code)
            history_data.append(
                {
                    "order_id": order.order_id,
                    "brand": order.voucher.brand,
                    "title": order.voucher.title,
                    "amount_paid": str(order.amount_paid),
                    "status": order.status,
                    "idempotency_key": order.idempotency_key,
                    "revealed_voucher_code": plain_code,
                    "created_at": order.created_at.strftime("%d %b %Y, %I:%M %p"),
                }
            )
        return Response(history_data)


class VoucherCheckoutView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [CheckoutRateThrottle]

    def post(self, request):
        voucher_id = request.data.get("voucher_id")
        idempotency_key = request.headers.get("X-Idempotency-Key") or request.data.get(
            "idempotency_key"
        )

        if not voucher_id:
            return Response(
                {"error": "voucher_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if idempotency_key:
            existing_log = IdempotencyLog.objects.filter(
                idempotency_key=idempotency_key
            ).first()
            if existing_log:
                return Response(
                    existing_log.response_body,
                    status=existing_log.status_code,
                )

        try:
            with transaction.atomic():
                voucher = (
                    Voucher.objects.select_for_update()
                    .filter(id=voucher_id, status="AVAILABLE")
                    .first()
                )
                if not voucher:
                    return Response(
                        {"error": "Voucher is out of stock or already claimed."},
                        status=status.HTTP_409_CONFLICT,
                    )

                wallet, _ = Wallet.objects.select_for_update().get_or_create(
                    user=request.user, defaults={"balance": 5000.00}
                )

                if wallet.balance < voucher.sale_price:
                    return Response(
                        {
                            "error": "Insufficient fake wallet balance.",
                            "current_balance": str(wallet.balance),
                            "voucher_price": str(voucher.sale_price),
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                wallet.balance -= voucher.sale_price
                wallet.save()

                # Checkout ke waqt UserWallet balance sync
                user_wallet, _ = UserWallet.objects.get_or_create(user=request.user)
                user_wallet.balance = wallet.balance
                user_wallet.save()

                plain_code = safe_decrypt_code(voucher.encrypted_code)

                voucher.status = "CLAIMED"
                voucher.claimed_by = request.user
                voucher.claimed_at = timezone.now()
                voucher.save()

                generated_order_id = f"ORD-{uuid.uuid4().hex[:10].upper()}"
                order = Order.objects.create(
                    order_id=generated_order_id,
                    user=request.user,
                    voucher=voucher,
                    amount_paid=voucher.sale_price,
                    status="COMPLETED",
                    idempotency_key=idempotency_key or str(uuid.uuid4()),
                )

                response_data = {
                    "order_id": order.order_id,
                    "status": "COMPLETED",
                    "payment_method": "In-App Fake Wallet",
                    "brand": voucher.brand,
                    "title": voucher.title,
                    "amount_deducted": str(voucher.sale_price),
                    "remaining_wallet_balance": str(wallet.balance),
                    "revealed_voucher_code": plain_code,
                    "claimed_at": voucher.claimed_at.isoformat(),
                }

                if idempotency_key:
                    IdempotencyLog.objects.create(
                        idempotency_key=idempotency_key,
                        user=request.user,
                        response_body=response_data,
                        status_code=status.HTTP_201_CREATED,
                    )

                return Response(response_data, status=status.HTTP_201_CREATED)

        except Exception as e:
            error_message = (
                f"{type(e).__name__}: {str(e)}" if str(e) else type(e).__name__
            )
            return Response(
                {"error": f"Transaction failed: {error_message}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


@method_decorator(csrf_exempt, name="dispatch")
class StandardLoginView(APIView):
    authentication_classes = []  # CSRF bypass
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username", "").strip()
        password = request.data.get("password", "").strip()

        if not username or not password:
            return Response(
                {"error": "Username aur password dono zaroori hain."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = authenticate(username=username, password=password)
        if not user:
            return Response(
                {"error": "Galat username ya password! Dobara koshish karein."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # Wallet verify/create
        wallet, _ = UserWallet.objects.get_or_create(user=user)
        if wallet.balance == 0:
            wallet.balance = 5000.00
            wallet.save()

        # JWT Tokens generate
        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "status": "success",
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "username": user.username,
                "wallet_balance": str(wallet.balance),
            },
            status=status.HTTP_200_OK,
        )
