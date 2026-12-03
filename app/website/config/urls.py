"""Routes du site : le musée à la racine, l'administration sous /admin/."""

from django.contrib import admin
from django.templatetags.static import static
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "favicon.ico",
        RedirectView.as_view(url=static("museum/img/favicon.svg"), permanent=True),
    ),
    path("", include("museum.urls")),
]
