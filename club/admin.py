from django.contrib import admin

from .models import Joueur, Match, MembreStaff


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ["adversaire", "date_heure", "lieu", "domicile", "score_lynx", "score_adversaire"]
    list_filter = ["domicile"]
    search_fields = ["adversaire"]


@admin.register(Joueur)
class JoueurAdmin(admin.ModelAdmin):
    list_display = ["numero", "prenom", "nom", "poste", "joueur_du_mois"]
    list_filter = ["poste", "joueur_du_mois"]
    search_fields = ["prenom", "nom"]


@admin.register(MembreStaff)
class MembreStaffAdmin(admin.ModelAdmin):
    list_display = ["prenom", "nom", "role", "ordre"]
