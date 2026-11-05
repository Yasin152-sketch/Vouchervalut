from rest_framework.throttling import UserRateThrottle, AnonRateThrottle

# Checkout ke liye: User ID ke hisab se rate limit
class CheckoutRateThrottle(UserRateThrottle):
    scope = 'checkout'

# Login ke liye: IP address ke hisab se rate limit
class LoginRateThrottle(AnonRateThrottle):
    scope = 'login'

    