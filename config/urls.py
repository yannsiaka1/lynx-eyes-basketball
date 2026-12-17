from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("club.urls")),
]

# Photos des joueurs et logos des partenaires envoyés depuis l'admin.
# Toujours servis en développement, et en production quand DJANGO_SERVE_MEDIA vaut 1.
if settings.SERVE_MEDIA:
    urlpatterns += [
        re_path(
            r"^%s(?P<path>.*)$" % settings.MEDIA_URL.lstrip("/"),
            serve,
            {"document_root": settings.MEDIA_ROOT},
        ),
    ]
