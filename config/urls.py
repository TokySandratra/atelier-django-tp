"""Root URL configuration: admin, authentication, pages and REST API."""

from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("api/", include("expenses.api_urls")),
    path("api-auth/", include("rest_framework.urls")),
    path("", include("wallets.urls")),
    path("", include("expenses.urls")),
    path("", RedirectView.as_view(pattern_name="wallets:list"), name="home"),
]
