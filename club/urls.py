from django.urls import path

from . import views

app_name = "club"

urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("matchs/", views.matchs, name="matchs"),
    path("equipe/", views.equipe, name="equipe"),
    path("club/", views.club, name="club"),
    path("soutenir/", views.soutenir, name="soutenir"),
]
