# from django.core.cache import caches
# from django.db import DatabaseError
# from rest_framework.throttling import SimpleRateThrottle, UserRateThrottle


# class ResilientThrottleMixin:
#     """
#     Uses persistent PostgreSQL DatabaseCache ('throttle') so rate limits
#     persist across Vercel serverless instances. Falls back safely to
#     in-memory cache ('default') if the cache table is not created yet.
#     """

#     def allow_request(self, request, view):
#         if self.rate is None:
#             return True

#         self.key = self.get_cache_key(request, view)
#         if self.key is None:
#             return True

#         try:
#             self.cache = caches["throttle"]
#             self.history = list(self.cache.get(self.key) or [])
#         except DatabaseError:
#             self.cache = caches["default"]
#             self.history = list(self.cache.get(self.key) or [])

#         self.now = self.timer()

#         while self.history and self.history[-1] <= self.now - self.duration:
#             self.history.pop()

#         if len(self.history) >= self.num_requests:
#             return self.throttle_failure()

#         return self.throttle_success()

#     def throttle_success(self):
#         self.history.insert(0, self.now)
#         try:
#             self.cache.set(self.key, self.history, self.duration)
#         except DatabaseError:
#             self.cache = caches["default"]
#             self.cache.set(self.key, self.history, self.duration)
#         return True


# class CheckoutRateThrottle(ResilientThrottleMixin, UserRateThrottle):
#     """Rate limit voucher checkout per authenticated user."""

#     scope = "checkout"


# class LoginRateThrottle(ResilientThrottleMixin, SimpleRateThrottle):
#     """Strict IP-based rate limit for login, OTP verify, and social enroll."""

#     scope = "login"

#     def get_cache_key(self, request, view):
#         ident = self.get_ident(request)
#         if not ident:
#             return None
#         return self.cache_format % {
#             "scope": self.scope,
#             "ident": ident,
#         }


# class OTPRateThrottle(ResilientThrottleMixin, SimpleRateThrottle):
#     """Strict IP-based rate limit for OTP emails to protect Brevo daily quota."""

#     scope = "otp"

#     def get_cache_key(self, request, view):
#         ident = self.get_ident(request)
#         if not ident:
#             return None
#         return self.cache_format % {
#             "scope": self.scope,
#             "ident": ident,
#         }

from django.core.cache import caches
from rest_framework.throttling import SimpleRateThrottle, UserRateThrottle


class ResilientThrottleMixin:
    """
    Uses PostgreSQL DatabaseCache ('throttle') for persistence on Vercel,
    and safely falls back to in-memory cache ('default') if needed.
    """

    def allow_request(self, request, view):
        if self.rate is None:
            return True

        self.key = self.get_cache_key(request, view)
        if self.key is None:
            return True

        try:
            self.cache = caches["throttle"]
            self.history = list(self.cache.get(self.key) or [])
        except Exception:
            self.cache = caches["default"]
            self.history = list(self.cache.get(self.key) or [])

        self.now = self.timer()

        while self.history and self.history[-1] <= self.now - self.duration:
            self.history.pop()

        if len(self.history) >= self.num_requests:
            return self.throttle_failure()

        return self.throttle_success()

    def throttle_success(self):
        self.history.insert(0, self.now)
        try:
            self.cache.set(self.key, self.history, self.duration)
        except Exception:
            self.cache = caches["default"]
            self.cache.set(self.key, self.history, self.duration)
        return True


class CheckoutRateThrottle(ResilientThrottleMixin, UserRateThrottle):
    """Max 3 voucher claims per minute per user."""

    scope = "checkout"


class LoginRateThrottle(ResilientThrottleMixin, SimpleRateThrottle):
    """Max 6 login/verify attempts per minute per IP."""

    scope = "login"

    def get_cache_key(self, request, view):
        ident = self.get_ident(request)
        if not ident:
            return None
        return self.cache_format % {
            "scope": self.scope,
            "ident": ident,
        }


class OTPRateThrottle(ResilientThrottleMixin, SimpleRateThrottle):
    """Max 2 email OTP requests per minute per IP."""

    scope = "otp"

    def get_cache_key(self, request, view):
        ident = self.get_ident(request)
        if not ident:
            return None
        return self.cache_format % {
            "scope": self.scope,
            "ident": ident,
        }
