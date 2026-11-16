# """
# URL configuration for core project.

# The `urlpatterns` list routes URLs to views. For more information please see:
#     https://docs.djangoproject.com/en/6.1/topics/http/urls/
# Examples:
# Function views
#     1. Add an import:  from my_app import views
#     2. Add a URL to urlpatterns:  path('', views.home, name='home')
# Class-based views
#     1. Add an import:  from other_app.views import Home
#     2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
# Including another URLconf
#     1. Import the include() function: from django.urls import include, path
#     2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
# """

# from django.contrib import admin
# from django.urls import path

# urlpatterns = [
#     path("admin/", admin.site.urls),
# ]


# core/urls.py
# from django.contrib import admin
# from django.urls import path, include
# from django.views.generic import TemplateView

# urlpatterns = [
#     path('admin/', admin.site.urls),
#     path('', TemplateView.as_view(template_name='index.html'), name='home'),
# ]


# from django.contrib import admin
# from django.urls import path, include
# from rest_framework_simplejwt.views import (
#     TokenObtainPairView,
#     TokenRefreshView,
# )

# urlpatterns = [
#     path("admin/", admin.site.urls),
#     # path('api/v1/vouchers/', include('vouchers.urls')),
#     # path('api/v1/orders/', include('orders.urls')),
#     path("api/v1/auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
#     path("api/v1/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
#     path("api/v1/vouchers/", include("vouchers.urls")),
#     path("api/v1/orders/", include("orders.urls")),
# ]
from django.contrib import admin
from django.urls import path, include
from orders.views import SocialQuickEnrollView
from django.views.generic import TemplateView
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from orders.views import StandardLoginView, SendPhoneOTPView, VerifyPhoneOTPView

urlpatterns = [
    # 1. Interactive Frontend Home
    path("", TemplateView.as_view(template_name="index.html"), name="home"),
    # 2. Django Admin Panel
    path("admin/", admin.site.urls),
    # 3. SimpleJWT Auth URLs
    path("api/v1/auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/v1/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # 4. App APIs
    path("api/v1/vouchers/", include("vouchers.urls")),
    path("api/v1/orders/", include("orders.urls")),
    path(
        "api/v1/auth/social/<str:provider>/",
        SocialQuickEnrollView.as_view(),
        name="social-enroll",
    ),
    # ... aapke baaki URLs ...
    path("api/v1/auth/send-otp/", SendPhoneOTPView.as_view(), name="send-phone-otp"),
    path(
        "api/v1/auth/verify-otp/", VerifyPhoneOTPView.as_view(), name="verify-phone-otp"
    ),
    path("api/v1/auth/login/", StandardLoginView.as_view(), name="standard-login"),
    path("api/v1/auth/send-otp/", SendPhoneOTPView.as_view(), name="send-otp"),
    path("api/v1/auth/verify-otp/", VerifyPhoneOTPView.as_view(), name="verify-otp"),
]
