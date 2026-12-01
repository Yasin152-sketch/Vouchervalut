from rest_framework.throttling import UserRateThrottle, AnonRateThrottle

# For checkout: Rate limits for users based on UserID!
class CheckoutRateThrottle(UserRateThrottle):
    scope = 'checkout'

# For login: Rate limit based on IP address
class LoginRateThrottle(AnonRateThrottle):
    scope = 'login'

    