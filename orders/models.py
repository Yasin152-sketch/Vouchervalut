# import uuid
# from django.db import models
# from django.contrib.auth.models import User
# from django.db.models.signals import post_save
# from django.dispatch import receiver
# from vouchers.models import Voucher


# class Wallet(models.Model):
#     user = models.OneToOneField(
#         User, on_delete=models.CASCADE, related_name="core_wallet_pass"
#     )
#     balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
#     updated_at = models.DateTimeField(auto_now=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         verbose_name = "User Wallet"
#         verbose_name_plural = "User Wallets"

#     def __str__(self):
#         return f"{self.user.username} | Balance: ₹{self.balance}"


# @receiver(post_save, sender=User)
# def create_user_wallet(sender, instance, created, **kwargs):
#     if created:
#         Wallet.objects.create(user=instance, balance=5000.00)


# class IdempotencyLog(models.Model):
#     idempotency_key = models.CharField(max_length=120, unique=True, db_index=True)
#     user = models.ForeignKey(
#         User,
#         on_delete=models.CASCADE,
#         null=True,
#         blank=True,
#         related_name="idempotency_logs",
#     )
#     response_body = models.JSONField(
#         help_text="Cached API response for duplicate requests"
#     )
#     status_code = models.PositiveIntegerField(default=200)
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         verbose_name = "Idempotency Log"
#         verbose_name_plural = "Idempotency Logs"
#         ordering = ["-created_at"]

#     def __str__(self):
#         username = self.user.username if self.user else "Anonymous"
#         return (
#             f"{self.idempotency_key[:12]}... | {username} | Status: {self.status_code}"
#         )


# class Order(models.Model):
#     STATUS_CHOICES = (
#         ("PENDING", "Pending"),
#         ("COMPLETED", "Completed"),
#         ("FAILED", "Failed"),
#     )

#     order_id = models.CharField(max_length=50, unique=True, db_index=True)
#     user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
#     voucher = models.ForeignKey(
#         Voucher, on_delete=models.PROTECT, related_name="orders"
#     )
#     amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
#     status = models.CharField(
#         max_length=20, choices=STATUS_CHOICES, default="COMPLETED"
#     )
#     idempotency_key = models.CharField(max_length=120, db_index=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         verbose_name = "Order"
#         verbose_name_plural = "Orders"
#         ordering = ["-created_at"]

#     def __str__(self):
#         return f"{self.order_id} - {self.user.username} (₹{self.amount_paid})"


# class UserWallet(models.Model):
#     user = models.OneToOneField(
#         User, on_delete=models.CASCADE, related_name="user_wallet_pass"
#     )
#     balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return f"{self.user.username}'s Wallet - ₹{self.balance}"


# from django.utils import timezone
# from datetime import timedelta
# class PhoneOTP(models.Model):
#     phone = models.CharField(max_length=255)
#     otp = models.CharField(max_length=6)
#     created_at = models.DateTimeField(auto_now_add=True)
#     is_verified = models.BooleanField(default=False)

#     def is_expired(self):
#         # The OTP will expire after 5 minutes.
#         return timezone.now() > self.created_at + timedelta(minutes=5)

#     def __str__(self):
#         return f"{self.phone} - {self.otp}"


from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from vouchers.models import Voucher


class Wallet(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="core_wallet_pass"
    )
    balance = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "User Wallet"
        verbose_name_plural = "User Wallets"

    def __str__(self):
        return f"{self.user.username} | Balance: ₹{self.balance}"


class IdempotencyLog(models.Model):
    idempotency_key = models.CharField(max_length=120, unique=True, db_index=True)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="idempotency_logs",
    )
    response_body = models.JSONField(
        help_text="Cached API response for duplicate requests"
    )
    status_code = models.PositiveIntegerField(default=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Idempotency Log"
        verbose_name_plural = "Idempotency Logs"
        ordering = ["-created_at"]

    def __str__(self):
        username = self.user.username if self.user else "Anonymous"
        return (
            f"{self.idempotency_key[:12]}... | {username} | Status: {self.status_code}"
        )


class Order(models.Model):
    STATUS_CHOICES = (
        ("PENDING", "Pending"),
        ("COMPLETED", "Completed"),
        ("FAILED", "Failed"),
    )

    order_id = models.CharField(max_length=50, unique=True, db_index=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    voucher = models.ForeignKey(
        Voucher, on_delete=models.PROTECT, related_name="orders"
    )
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="COMPLETED"
    )
    idempotency_key = models.CharField(max_length=120, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Order"
        verbose_name_plural = "Orders"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.order_id} - {self.user.username} (₹{self.amount_paid})"


class UserWallet(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="user_wallet_pass"
    )
    balance = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Wallet - ₹{self.balance}"


class PhoneOTP(models.Model):
    phone = models.CharField(max_length=255)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    def is_expired(self):
        # The OTP will expire after 5 minutes.
        return timezone.now() > self.created_at + timedelta(minutes=5)

    def __str__(self):
        return f"{self.phone} - {self.otp}"


@receiver(post_save, sender=User)
def create_user_wallet(sender, instance, created, **kwargs):
    if created:
        Wallet.objects.get_or_create(
            user=instance, defaults={"balance": Decimal("5000.00")}
        )


@receiver(post_save, sender=Wallet)
def sync_user_wallet(sender, instance, **kwargs):
    """Automatically keeps UserWallet synced whenever Wallet is edited or upgraded."""
    UserWallet.objects.update_or_create(
        user=instance.user, defaults={"balance": instance.balance}
    )
