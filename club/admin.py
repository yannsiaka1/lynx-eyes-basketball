from django.contrib import admin

from .models import EtapeHistoire, Entrainement, InfosClub, Joueur, Match, MembreStaff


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


@admin.register(InfosClub)
class InfosClubAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        # Une seule fiche d'informations pour tout le club.
        return not InfosClub.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(EtapeHistoire)
class EtapeHistoireAdmin(admin.ModelAdmin):
    list_display = ["annee", "titre"]


@admin.register(Entrainement)
class EntrainementAdmin(admin.ModelAdmin):
    list_display = ["jour", "heure_debut", "heure_fin"]
