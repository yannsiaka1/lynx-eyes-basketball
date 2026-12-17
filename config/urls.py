from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("club.urls")),
]

# En développement, Django sert lui-même les photos envoyées depuis l'admin.
# En production, ce sera le serveur web qui s'en chargera.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
