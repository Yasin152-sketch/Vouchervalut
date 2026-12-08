# import random
# import uuid
# from decimal import Decimal
# import requests

# from django.conf import settings
# from django.contrib.auth import authenticate
# from django.contrib.auth.models import User
# from django.core.mail import send_mail
# from django.db import transaction
# from django.utils import timezone
# from django.utils.decorators import method_decorator
# from django.views.decorators.csrf import csrf_exempt

# from rest_framework import status
# from rest_framework.permissions import AllowAny, IsAuthenticated
# from rest_framework.response import Response
# from rest_framework.views import APIView
# from rest_framework_simplejwt.tokens import RefreshToken

# from vouchers.crypto_utils import decrypt_voucher_code
# from vouchers.models import Voucher

# from .models import IdempotencyLog, Order, PhoneOTP, UserWallet, Wallet
# from .throttles import CheckoutRateThrottle

# # ==========================================
# # HELPER FUNCTIONS
# # ==========================================


# def safe_decrypt_code(raw_code: str) -> str:
#     """
#     Safely decrypts voucher code without crashing atomic transactions.
#     Handles plain text, byte-string wrappers, or key mismatches gracefully.
#     """
#     if not raw_code:
#         return "VOUCHER-CODE"

#     cleaned_code = str(raw_code).strip()
#     if (cleaned_code.startswith("b'") and cleaned_code.endswith("'")) or (
#         cleaned_code.startswith('b"') and cleaned_code.endswith('"')
#     ):
#         cleaned_code = cleaned_code[2:-1]

#     try:
#         return decrypt_voucher_code(cleaned_code)
#     except Exception:
#         # Returns raw code if the input is plain text or invalid
#         return cleaned_code


# def send_email_otp(recipient_email, otp_code):
#     """Bulletproof Email Dispatcher:
#     If the Gmail service is up and running, the email will be sent;
#     otherwise, it will print the code to the terminal and prevent the app from crashing.
#     """
#     subject = "VoucherVault — Your 2FA Security Code"
#     message = (
#         f"Hello,\n\n"
#         f"Your 6-digit secure authentication code is: {otp_code}\n\n"
#         f"This code will expire in 5 minutes. Do not share it with anyone.\n\n"
#         f"Regards,\n"
#         f"VoucherVault Security Engine"
#     )
#     from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "admin@vouchervault.dev")

#     try:
#         send_mail(
#             subject=subject,
#             message=message,
#             from_email=from_email,
#             recipient_list=[recipient_email],
#             fail_silently=False,
#         )
#         print(f"\n[GMAIL SMTP SUCCESS] Email successfully sent to {recipient_email}\n")
#         return True
#     except Exception as e:
#         print(f"\n=======================================================")
#         print(f" [SMTP BLOCKED/FAILED]: {e}")
#         print(f" [FALLBACK TERMINAL OTP] Email: {recipient_email}")
#         print(f" SECURE 2FA VERIFICATION CODE: >>> {otp_code} <<<")
#         print(f"=======================================================\n")
#         return True


# def send_real_sms(phone_number, otp_code):
#     """
#     Fast2SMS API Sender or Terminal Console Fallback
#     """
#     api_key = getattr(settings, "FAST2SMS_API_KEY", None)

#     if api_key:
#         url = "https://www.fast2sms.com/dev/bulkV2"
#         payload = {
#             "variables_values": otp_code,
#             "route": "otp",
#             "numbers": str(phone_number)[-10:],
#         }
#         headers = {"authorization": api_key}
#         try:
#             res = requests.post(url, data=payload, headers=headers, timeout=5)
#             return res.json()
#         except Exception as e:
#             print("SMS Gateway Error:", e)

#     # Console fallback
#     print(f"\n=======================================================")
#     print(f" [VOUCHERVAULT SMS GATEWAY] Real SMS to +91-{str(phone_number)[-10:]}")
#     print(f" SECURE 2FA VERIFICATION OTP: >>> {otp_code} <<<")
#     print(f"=======================================================\n")
#     return {"return": True, "message": "Printed to console"}


# # ==========================================
# # AUTHENTICATION VIEWS
# # ==========================================


# @method_decorator(csrf_exempt, name="dispatch")
# class SendPhoneOTPView(APIView):
#     authentication_classes = []  # CSRF bypass
#     permission_classes = [AllowAny]

#     def post(self, request):
#         # Read the dynamic email/phone received from the frontend
#         email_or_phone = request.data.get("email") or request.data.get("phone") or ""
#         email_clean = str(email_or_phone).strip().lower()

#         if not email_clean or "@" not in email_clean:
#             return Response(
#                 {"error": "Kripya valid email address enter karein."},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         # 6-digit random code
#         otp_code = str(random.randint(100000, 999999))

#         # Database me store karein
#         PhoneOTP.objects.filter(phone=email_clean).delete()
#         PhoneOTP.objects.create(phone=email_clean, otp=otp_code)

#         # Email dispatch logic
#         try:
#             subject = "VoucherVault — Your 2FA Security Code"
#             message = (
#                 f"Hello,\n\n"
#                 f"Your 6-digit secure authentication code is: {otp_code}\n\n"
#                 f"This code will expire in 5 minutes. Do not share it with anyone.\n\n"
#                 f"Regards,\n"
#                 f"VoucherVault Security Engine"
#             )
#             from_email = getattr(
#                 settings,
#                 "DEFAULT_FROM_EMAIL",
#                 getattr(settings, "EMAIL_HOST_USER", "noreply@vouchervault.dev"),
#             )

#             send_mail(
#                 subject=subject,
#                 message=message,
#                 from_email=from_email,
#                 recipient_list=[email_clean],  # Dynamic target email
#                 fail_silently=False,
#             )
#             print(
#                 f"\n[GMAIL SMTP SUCCESS] OTP {otp_code} dispatched to target: {email_clean}\n"
#             )
#         except Exception as smtp_err:
#             print(f"\n[SMTP ERROR]: {smtp_err}")
#             print(f"[FALLBACK LOG] Target: {email_clean} | CODE: >>> {otp_code} <<<\n")

#         return Response(
#             {
#                 "status": "success",
#                 "message": f"Verification code sent to {email_clean}",
#                 "email": email_clean,
#             },
#             status=status.HTTP_200_OK,
#         )


# @method_decorator(csrf_exempt, name="dispatch")
# class VerifyPhoneOTPView(APIView):
#     authentication_classes = []
#     permission_classes = [AllowAny]

#     def post(self, request):
#         try:
#             email_or_phone = (
#                 request.data.get("email") or request.data.get("phone") or ""
#             )
#             otp = request.data.get("otp")

#             if not email_or_phone or not otp:
#                 return Response(
#                     {"error": "Email and OPT are both mandatory!."},
#                     status=status.HTTP_400_BAD_REQUEST,
#                 )

#             email_clean = str(email_or_phone).strip().lower()
#             record = (
#                 PhoneOTP.objects.filter(phone=email_clean, is_verified=False)
#                 .order_by("-created_at")
#                 .first()
#             )

#             if not record:
#                 return Response(
#                     {"error": "No active OTP found. Please request an OTP first.."},
#                     status=status.HTTP_400_BAD_REQUEST,
#                 )

#             if record.is_expired():
#                 return Response(
#                     {
#                         "error": "The OTP has expired (5-minute limit). Request a new code."
#                     },
#                     status=status.HTTP_400_BAD_REQUEST,
#                 )

#             if record.otp != str(otp).strip():
#                 return Response(
#                     {"error": "Incorrect verification code! Enter the correct 6-digit code."},
#                     status=status.HTTP_400_BAD_REQUEST,
#                 )

#             record.is_verified = True
#             record.save()

#             username = email_clean.split("@")[0]
#             user, created = User.objects.get_or_create(
#                 username=username, defaults={"email": email_clean}
#             )

#             # Keep both UserWallet and Wallet in sync
#             user_wallet, _ = UserWallet.objects.get_or_create(user=user)
#             if created or user_wallet.balance == 0:
#                 user_wallet.balance = 5000.00
#                 user_wallet.save()

#             wallet, _ = Wallet.objects.get_or_create(
#                 user=user, defaults={"balance": 5000.00}
#             )

#             refresh = RefreshToken.for_user(user)

#             return Response(
#                 {
#                     "status": "success",
#                     "access": str(refresh.access_token),
#                     "refresh": str(refresh),
#                     "username": user.username,
#                     "wallet_balance": str(wallet.balance),
#                     "is_new_user": created,
#                 },
#                 status=status.HTTP_200_OK,
#             )

#         except Exception as e:
#             return Response(
#                 {"error": f"Verification Error: {str(e)}"},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             )


# @method_decorator(csrf_exempt, name="dispatch")
# class SocialQuickEnrollView(APIView):
#     authentication_classes = []
#     permission_classes = [AllowAny]

#     def post(self, request, provider):
#         try:
#             username = f"user_{provider}"
#             email = f"{username}@vouchervault.dev"

#             user, created = User.objects.get_or_create(
#                 username=username, defaults={"email": email}
#             )

#             user_wallet, _ = UserWallet.objects.get_or_create(user=user)
#             if created or user_wallet.balance == 0:
#                 user_wallet.balance = 5000.00
#                 user_wallet.save()

#             wallet, _ = Wallet.objects.get_or_create(
#                 user=user, defaults={"balance": 5000.00}
#             )

#             refresh = RefreshToken.for_user(user)
#             return Response(
#                 {
#                     "access": str(refresh.access_token),
#                     "refresh": str(refresh),
#                     "username": user.username,
#                     "wallet_balance": str(wallet.balance),
#                     "enrolled_new_user": created,
#                 },
#                 status=status.HTTP_200_OK,
#             )
#         except Exception as e:
#             return Response(
#                 {"error": f"Social Login Error: {str(e)}"},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             )


# # ==========================================
# # WALLET & ORDER VIEWS
# # ==========================================


# class OrderHealthCheckView(APIView):
#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         return Response(
#             {
#                 "message": f"Hello {request.user.username}, you are authenticated!",
#                 "user_id": request.user.id,
#                 "username": request.user.username,
#                 "status": "ONLINE & AUTHENTICATED",
#             }
#         )


# class WalletDetailView(APIView):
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
#                 "updated_at": wallet.updated_at.isoformat(),
#             }
#         )

#     def post(self, request):
#         try:
#             add_amount = Decimal(str(request.data.get("amount", 1000.00)))
#             wallet, _ = Wallet.objects.get_or_create(
#                 user=request.user, defaults={"balance": 5000.00}
#             )
#             wallet.balance += add_amount
#             wallet.save()

#             # Keep the user wallet in sync as well
#             user_wallet, _ = UserWallet.objects.get_or_create(user=request.user)
#             user_wallet.balance = wallet.balance
#             user_wallet.save()

#             return Response(
#                 {
#                     "message": f"Successfully credited ₹{add_amount} fake money!",
#                     "new_balance": str(wallet.balance),
#                 }
#             )
#         except Exception as e:
#             return Response(
#                 {"error": f"Wallet top-up failed: {str(e)}"},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )


# class MyOrdersHistoryView(APIView):
#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         orders = (
#             Order.objects.filter(user=request.user)
#             .select_related("voucher")
#             .order_by("-created_at")
#         )
#         history_data = []
#         for order in orders:
#             plain_code = safe_decrypt_code(order.voucher.encrypted_code)
#             history_data.append(
#                 {
#                     "order_id": order.order_id,
#                     "brand": order.voucher.brand,
#                     "title": order.voucher.title,
#                     "amount_paid": str(order.amount_paid),
#                     "status": order.status,
#                     "idempotency_key": order.idempotency_key,
#                     "revealed_voucher_code": plain_code,
#                     "created_at": order.created_at.strftime("%d %b %Y, %I:%M %p"),
#                 }
#             )
#         return Response(history_data)


# class VoucherCheckoutView(APIView):
#     permission_classes = [IsAuthenticated]
#     throttle_classes = [CheckoutRateThrottle]

#     def post(self, request):
#         voucher_id = request.data.get("voucher_id")
#         idempotency_key = request.headers.get("X-Idempotency-Key") or request.data.get(
#             "idempotency_key"
#         )

#         if not voucher_id:
#             return Response(
#                 {"error": "voucher_id is required."},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         if idempotency_key:
#             existing_log = IdempotencyLog.objects.filter(
#                 idempotency_key=idempotency_key
#             ).first()
#             if existing_log:
#                 return Response(
#                     existing_log.response_body,
#                     status=existing_log.status_code,
#                 )

#         try:
#             with transaction.atomic():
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

#                 if wallet.balance < voucher.sale_price:
#                     return Response(
#                         {
#                             "error": "Insufficient fake wallet balance.",
#                             "current_balance": str(wallet.balance),
#                             "voucher_price": str(voucher.sale_price),
#                         },
#                         status=status.HTTP_400_BAD_REQUEST,
#                     )

#                 wallet.balance -= voucher.sale_price
#                 wallet.save()

#                 # UserWallet balance sync at checkout
#                 user_wallet, _ = UserWallet.objects.get_or_create(user=request.user)
#                 user_wallet.balance = wallet.balance
#                 user_wallet.save()

#                 plain_code = safe_decrypt_code(voucher.encrypted_code)

#                 voucher.status = "CLAIMED"
#                 voucher.claimed_by = request.user
#                 voucher.claimed_at = timezone.now()
#                 voucher.save()

#                 generated_order_id = f"ORD-{uuid.uuid4().hex[:10].upper()}"
#                 order = Order.objects.create(
#                     order_id=generated_order_id,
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

#                 if idempotency_key:
#                     IdempotencyLog.objects.create(
#                         idempotency_key=idempotency_key,
#                         user=request.user,
#                         response_body=response_data,
#                         status_code=status.HTTP_201_CREATED,
#                     )

#                 return Response(response_data, status=status.HTTP_201_CREATED)

#         except Exception as e:
#             error_message = (
#                 f"{type(e).__name__}: {str(e)}" if str(e) else type(e).__name__
#             )
#             return Response(
#                 {"error": f"Transaction failed: {error_message}"},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             )


# @method_decorator(csrf_exempt, name="dispatch")
# class StandardLoginView(APIView):
#     authentication_classes = []  # CSRF bypass
#     permission_classes = [AllowAny]

#     def post(self, request):
#         username = request.data.get("username", "").strip()
#         password = request.data.get("password", "").strip()

#         if not username or not password:
#             return Response(
#                 {"error": "Both username and password are required.."},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         user = authenticate(username=username, password=password)
#         if not user:
#             return Response(
#                 {"error": "Incorrect username or password! Please try again.."},
#                 status=status.HTTP_401_UNAUTHORIZED,
#             )

#         # Wallet verify/create
#         wallet, _ = UserWallet.objects.get_or_create(user=user)
#         if wallet.balance == 0:
#             wallet.balance = 5000.00
#             wallet.save()

#         # JWT Tokens generate
#         refresh = RefreshToken.for_user(user)

#         return Response(
#             {
#                 "status": "success",
#                 "access": str(refresh.access_token),
#                 "refresh": str(refresh),
#                 "username": user.username,
#                 "wallet_balance": str(wallet.balance),
#             },
#             status=status.HTTP_200_OK,
#         )


import random
import uuid
from decimal import Decimal, InvalidOperation
from datetime import timedelta, timezone as dt_timezone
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

from .models import IdempotencyLog, Order, PhoneOTP, Wallet
from .throttles import CheckoutRateThrottle

MAX_WALLET_BALANCE = Decimal("99999999.99")
INITIAL_WALLET_BALANCE = Decimal("5000.00")


# ==========================================
# HELPER FUNCTIONS
# ==========================================


IST_TZ = dt_timezone(timedelta(hours=5, minutes=30))


def format_ist_datetime(dt) -> str:
    if not dt:
        return ""
    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt, dt_timezone.utc)
    return dt.astimezone(IST_TZ).strftime("%d %b %Y, %I:%M %p")


def is_admin_user(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_staff or user.is_superuser))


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
        return cleaned_code


def send_email_otp(recipient_email, otp_code):
    """
    Bulletproof Email Dispatcher:
    Sends email via Gmail SMTP; falls back to console log on error.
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
        print("\n=======================================================")
        print(f" [SMTP BLOCKED/FAILED]: {e}")
        print(f" [FALLBACK TERMINAL OTP] Email: {recipient_email}")
        print(f" SECURE 2FA VERIFICATION CODE: >>> {otp_code} <<<")
        print("=======================================================\n")
        return True


def send_real_sms(phone_number, otp_code):
    """
    Fast2SMS API Sender or Terminal Console Fallback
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

    print("\n=======================================================")
    print(f" [VOUCHERVAULT SMS GATEWAY] Real SMS to +91-{str(phone_number)[-10:]}")
    print(f" SECURE 2FA VERIFICATION OTP: >>> {otp_code} <<<")
    print("=======================================================\n")
    return {"return": True, "message": "Printed to console"}


# ==========================================
# AUTHENTICATION VIEWS
# ==========================================


@method_decorator(csrf_exempt, name="dispatch")
class SendPhoneOTPView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        email_or_phone = request.data.get("email") or request.data.get("phone") or ""
        email_clean = str(email_or_phone).strip().lower()

        if not email_clean or "@" not in email_clean:
            return Response(
                {"error": "Kripya valid email address enter karein."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        otp_code = str(random.randint(100000, 999999))

        PhoneOTP.objects.filter(phone=email_clean).delete()
        PhoneOTP.objects.create(phone=email_clean, otp=otp_code)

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
                recipient_list=[email_clean],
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
                    {"error": "Email and OTP are both mandatory."},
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
                    {"error": "No active OTP found. Please request an OTP first."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if record.is_expired():
                return Response(
                    {
                        "error": "The OTP has expired (5-minute limit). Request a new code."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if record.otp != str(otp).strip():
                return Response(
                    {
                        "error": "Incorrect verification code! Enter the correct 6-digit code."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            record.is_verified = True
            record.save()

            username = email_clean.split("@")[0]
            user, created = User.objects.get_or_create(
                username=username, defaults={"email": email_clean}
            )

            wallet, _ = Wallet.objects.get_or_create(
                user=user, defaults={"balance": INITIAL_WALLET_BALANCE}
            )

            refresh = RefreshToken.for_user(user)

            return Response(
                {
                    "status": "success",
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                    "username": user.username,
                    "wallet_balance": str(wallet.balance),
                    "is_admin": is_admin_user(user),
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

            wallet, _ = Wallet.objects.get_or_create(
                user=user, defaults={"balance": INITIAL_WALLET_BALANCE}
            )

            refresh = RefreshToken.for_user(user)
            return Response(
                {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                    "username": user.username,
                    "wallet_balance": str(wallet.balance),
                    "is_admin": is_admin_user(user),
                    "enrolled_new_user": created,
                },
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            return Response(
                {"error": f"Social Login Error: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


@method_decorator(csrf_exempt, name="dispatch")
class StandardLoginView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        username = str(request.data.get("username", "")).strip()
        password = str(request.data.get("password", "")).strip()

        if not username or not password:
            return Response(
                {"error": "Both username and password are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = authenticate(username=username, password=password)
        if not user:
            return Response(
                {"error": "Incorrect username or password! Please try again."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        wallet, _ = Wallet.objects.get_or_create(
            user=user, defaults={"balance": INITIAL_WALLET_BALANCE}
        )

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "status": "success",
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "username": user.username,
                "wallet_balance": str(wallet.balance),
                "is_admin": is_admin_user(user),
            },
            status=status.HTTP_200_OK,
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
                "is_admin": is_admin_user(request.user),
                "status": "ONLINE & AUTHENTICATED",
            }
        )


class WalletDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        wallet, _ = Wallet.objects.get_or_create(
            user=request.user, defaults={"balance": INITIAL_WALLET_BALANCE}
        )
        admin_flag = is_admin_user(request.user)

        response_payload = {
            "username": request.user.username,
            "wallet_balance": str(wallet.balance),
            "currency": "INR (Test Fake Money)",
            "updated_at": wallet.updated_at.isoformat(),
            "is_admin": admin_flag,
        }

        if admin_flag:
            managed_wallets = []
            for u in User.objects.all().order_by("username"):
                u_wallet, _ = Wallet.objects.get_or_create(
                    user=u, defaults={"balance": INITIAL_WALLET_BALANCE}
                )
                managed_wallets.append(
                    {
                        "user_id": u.id,
                        "username": u.username,
                        "email": u.email,
                        "balance": str(u_wallet.balance),
                        "is_admin": is_admin_user(u),
                    }
                )
            response_payload["managed_wallets"] = managed_wallets

        return Response(response_payload)

    def post(self, request):
        # Strictly block non-admin users from editing or upgrading any wallet balance
        if not is_admin_user(request.user):
            return Response(
                {
                    "error": "Access Denied: Only administrators can edit or upgrade wallet balances."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        action = str(request.data.get("action", "add")).strip().lower()
        if action not in ("add", "set"):
            return Response(
                {"error": "Invalid action. Allowed actions are 'add' or 'set'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        raw_amount = request.data.get("amount")
        if raw_amount is None or str(raw_amount).strip() == "":
            return Response(
                {"error": "Amount is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            amount = Decimal(str(raw_amount)).quantize(Decimal("0.01"))
        except (InvalidOperation, ValueError, TypeError):
            return Response(
                {"error": "Please enter a valid numeric amount."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if action == "add" and amount <= Decimal("0.00"):
            return Response(
                {"error": "Upgrade amount must be greater than ₹0.00."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if action == "set" and amount < Decimal("0.00"):
            return Response(
                {"error": "Wallet balance cannot be negative."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        target_username = str(
            request.data.get("username") or request.user.username
        ).strip()
        target_user = User.objects.filter(username=target_username).first()

        if not target_user:
            return Response(
                {"error": f"User '@{target_username}' not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            with transaction.atomic():
                wallet, _ = Wallet.objects.select_for_update().get_or_create(
                    user=target_user, defaults={"balance": INITIAL_WALLET_BALANCE}
                )

                new_balance = (
                    amount if action == "set" else (wallet.balance + amount)
                ).quantize(Decimal("0.01"))

                if new_balance > MAX_WALLET_BALANCE:
                    return Response(
                        {
                            "error": f"Balance cannot exceed maximum limit of ₹{MAX_WALLET_BALANCE}."
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                wallet.balance = new_balance
                wallet.save()

            message = (
                f"Updated @{target_user.username}'s balance to ₹{wallet.balance}"
                if action == "set"
                else f"Upgraded @{target_user.username}'s wallet by +₹{amount}"
            )

            return Response(
                {
                    "message": message,
                    "target_username": target_user.username,
                    "action": action,
                    "new_balance": str(wallet.balance),
                },
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            return Response(
                {"error": f"Wallet update failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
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
                    # "created_at": order.created_at.strftime("%d %b %Y, %I:%M %p"),
                    "created_at": format_ist_datetime(
                        order.voucher.claimed_at or order.created_at
                    ),
                }
            )
        return Response(history_data)


# class VoucherCheckoutView(APIView):
#     permission_classes = [IsAuthenticated]
#     throttle_classes = [CheckoutRateThrottle]

#     def post(self, request):
#         voucher_id = request.data.get("voucher_id")
#         idempotency_key = request.headers.get("X-Idempotency-Key") or request.data.get(
#             "idempotency_key"
#         )

#         if not voucher_id:
#             return Response(
#                 {"error": "voucher_id is required."},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         if idempotency_key:
#             existing_log = IdempotencyLog.objects.filter(
#                 idempotency_key=idempotency_key
#             ).first()
#             if existing_log:
#                 return Response(
#                     existing_log.response_body,
#                     status=existing_log.status_code,
#                 )

#         try:
#             with transaction.atomic():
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
#                     user=request.user, defaults={"balance": INITIAL_WALLET_BALANCE}
#                 )

#                 if wallet.balance < voucher.sale_price:
#                     return Response(
#                         {
#                             "error": "Insufficient wallet balance. Contact an admin to upgrade your balance.",
#                             "current_balance": str(wallet.balance),
#                             "voucher_price": str(voucher.sale_price),
#                         },
#                         status=status.HTTP_400_BAD_REQUEST,
#                     )

#                 wallet.balance -= voucher.sale_price
#                 wallet.save()

#                 plain_code = safe_decrypt_code(voucher.encrypted_code)

#                 voucher.status = "CLAIMED"
#                 voucher.claimed_by = request.user
#                 voucher.claimed_at = timezone.now()
#                 voucher.save()

#                 generated_order_id = f"ORD-{uuid.uuid4().hex[:10].upper()}"
#                 order = Order.objects.create(
#                     order_id=generated_order_id,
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

#                 if idempotency_key:
#                     IdempotencyLog.objects.create(
#                         idempotency_key=idempotency_key,
#                         user=request.user,
#                         response_body=response_data,
#                         status_code=status.HTTP_201_CREATED,
#                     )

#                 return Response(response_data, status=status.HTTP_201_CREATED)

#         except Exception as e:
#             error_message = (
#                 f"{type(e).__name__}: {str(e)}" if str(e) else type(e).__name__
#             )
#             return Response(
#                 {"error": f"Transaction failed: {error_message}"},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             )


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
                    Voucher.objects.select_for_update().filter(id=voucher_id).first()
                )
                if not voucher:
                    return Response(
                        {
                            "error": "Voucher not found in database. Please add AVAILABLE vouchers in Django Admin."
                        },
                        status=status.HTTP_404_NOT_FOUND,
                    )

                if str(voucher.status).strip().upper() != "AVAILABLE":
                    return Response(
                        {"error": "Voucher is out of stock or already claimed."},
                        status=status.HTTP_409_CONFLICT,
                    )

                wallet, _ = Wallet.objects.select_for_update().get_or_create(
                    user=request.user, defaults={"balance": INITIAL_WALLET_BALANCE}
                )

                if wallet.balance < voucher.sale_price:
                    return Response(
                        {
                            "error": "Insufficient wallet balance. Contact an admin to upgrade your balance.",
                            "current_balance": str(wallet.balance),
                            "voucher_price": str(voucher.sale_price),
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                wallet.balance -= voucher.sale_price
                wallet.save()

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
                    "amount_paid": str(order.amount_paid),
                    "amount_deducted": str(voucher.sale_price),
                    "remaining_wallet_balance": str(wallet.balance),
                    "revealed_voucher_code": plain_code,
                    "claimed_at": voucher.claimed_at.isoformat(),
                    # "created_at": order.created_at.strftime("%d %b %Y, %I:%M %p"),
                    "created_at": format_ist_datetime(
                        voucher.claimed_at or order.created_at
                    ),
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
