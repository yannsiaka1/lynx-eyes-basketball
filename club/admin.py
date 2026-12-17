from django.contrib import admin

from .models import (
    Besoin,
    EtapeHistoire,
    Entrainement,
    InfosClub,
    Joueur,
    Match,
    MembreStaff,
    OffrePartenaire,
    Parrain,
    Partenaire,
)


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ["adversaire", "date_heure", "lieu", "domicile", "score_lynx", "score_adversaire"]
    list_filter = ["domicile"]
    search_fields = ["adversaire"]


@admin.register(Joueur)
class JoueurAdmin(admin.ModelAdmin):
    list_display = ["numero", "prenom", "nom", "poste", "a_une_photo", "joueur_du_mois"]
    list_filter = ["poste", "joueur_du_mois"]
    search_fields = ["prenom", "nom"]

    @admin.display(boolean=True, description="photo")
    def a_une_photo(self, joueur):
        return bool(joueur.photo)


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


@admin.register(Besoin)
class BesoinAdmin(admin.ModelAdmin):
    list_display = ["titre", "montant", "montant_recu", "pourcentage", "ordre"]
    list_editable = ["montant_recu", "ordre"]


@admin.register(OffrePartenaire)
class OffrePartenaireAdmin(admin.ModelAdmin):
    list_display = ["nom", "montant_minimum", "mise_en_avant", "ordre"]


@admin.register(Partenaire)
class PartenaireAdmin(admin.ModelAdmin):
    list_display = ["nom", "site_web", "a_un_logo", "ordre"]

    @admin.display(boolean=True, description="logo")
    def a_un_logo(self, partenaire):
        return bool(partenaire.logo)


@admin.register(Parrain)
class ParrainAdmin(admin.ModelAdmin):
    list_display = ["nom_affiche", "ajoute_le"]
