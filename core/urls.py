# from django.contrib import admin
# from django.urls import path, include
# from orders.views import SocialQuickEnrollView
# from django.views.generic import TemplateView
# from rest_framework_simplejwt.views import (
#     TokenObtainPairView,
#     TokenRefreshView,
# )
# from orders.views import StandardLoginView, SendPhoneOTPView, VerifyPhoneOTPView
# from django.http import HttpResponse
# from django.urls import path
# from django.http import HttpResponse


# def robots_txt(request):
#     domain = request.build_absolute_uri("/").rstrip("/")
#     content = (
#         "User-agent: *\n"
#         "Allow: /\n"
#         "Disallow: /admin/\n"
#         "Disallow: /api/\n"
#         f"Sitemap: {domain}/sitemap.xml\n"
#     )
#     return HttpResponse(content, content_type="text/plain")


# def sitemap_xml(request):
#     domain = request.build_absolute_uri("/").rstrip("/")
#     xml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
#   <url>
#     <loc>{domain}/</loc>
#     <changefreq>weekly</changefreq>
#     <priority>1.0</priority>
#   </url>
# </urlset>"""
#     return HttpResponse(xml, content_type="application/xml")


# urlpatterns = [
#     # 1. Interactive Frontend Home
#     path("", TemplateView.as_view(template_name="index.html"), name="home"),
#     # 2. Django Admin Panel
#     path("admin/", admin.site.urls),
#     # 3. SimpleJWT Auth URLs
#     path("api/v1/auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
#     path("api/v1/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
#     # 4. App APIs
#     path("api/v1/vouchers/", include("vouchers.urls")),
#     path("api/v1/orders/", include("orders.urls")),
#     path(
#         "api/v1/auth/social/<str:provider>/",
#         SocialQuickEnrollView.as_view(),
#         name="social-enroll",
#     ),
#     # ... aapke baaki URLs ...
#     path("api/v1/auth/send-otp/", SendPhoneOTPView.as_view(), name="send-phone-otp"),
#     path(
#         "api/v1/auth/verify-otp/", VerifyPhoneOTPView.as_view(), name="verify-phone-otp"
#     ),
#     path("api/v1/auth/login/", StandardLoginView.as_view(), name="standard-login"),
#     path("api/v1/auth/send-otp/", SendPhoneOTPView.as_view(), name="send-otp"),
#     path("api/v1/auth/verify-otp/", VerifyPhoneOTPView.as_view(), name="verify-otp"),
#     path("robots.txt", robots_txt),
#     path("sitemap.xml", sitemap_xml),
# ]


from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path
from django.views.generic import TemplateView
from rest_framework_simplejwt.views import TokenRefreshView

from orders.views import (
    RegisterUserView,
    SendPhoneOTPView,
    SocialQuickEnrollView,
    StandardLoginView,
    VerifyPhoneOTPView,
)


def robots_txt(request):
    domain = request.build_absolute_uri("/").rstrip("/")
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin/\n"
        "Disallow: /api/\n"
        f"Sitemap: {domain}/sitemap.xml\n"
    )
    return HttpResponse(content, content_type="text/plain")


def sitemap_xml(request):
    domain = request.build_absolute_uri("/").rstrip("/")
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{domain}/</loc>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>"""
    return HttpResponse(xml, content_type="application/xml")


urlpatterns = [
    # 1. Interactive Frontend Home
    path("", TemplateView.as_view(template_name="index.html"), name="home"),
    # 2. Django Admin Panel
    path("admin/", admin.site.urls),
    # 3. Auth & SimpleJWT URLs (Password + Email OTP + Create Account)
    path("api/v1/auth/register/", RegisterUserView.as_view(), name="register-user"),
    path("api/v1/auth/login/", StandardLoginView.as_view(), name="standard-login"),
    path("api/v1/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/v1/auth/send-otp/", SendPhoneOTPView.as_view(), name="send-otp"),
    path("api/v1/auth/verify-otp/", VerifyPhoneOTPView.as_view(), name="verify-otp"),
    path(
        "api/v1/auth/social/<str:provider>/",
        SocialQuickEnrollView.as_view(),
        name="social-enroll",
    ),
    # 4. App APIs
    path("api/v1/vouchers/", include("vouchers.urls")),
    path("api/v1/orders/", include("orders.urls")),
    # 5. SEO Files
    path("robots.txt", robots_txt),
    path("sitemap.xml", sitemap_xml),
]
