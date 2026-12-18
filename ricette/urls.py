from django.urls import include, path, re_path

from ricette import views
from ricette.api import api

urlpatterns = [
    # Accounts: allauth's headless API for the browser client, under /api/auth/browser/v1/.
    path("api/auth/", include("allauth.headless.urls")),
    path("api/", api.urls),
    path("diagnostics/", views.diagnostics, name="diagnostics"),
    path("", views.spa_index, name="spa"),
    # Every other path is a client-side route of the browser app, except API paths,
    # which must 404 rather than return the start page.
    re_path(r"^(?!api/)(?P<route>.+)$", views.spa_index),
]
