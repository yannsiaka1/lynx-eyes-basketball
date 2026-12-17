from .models import Entrainement, InfosClub


def infos_club(request):
    """Rend les informations du club disponibles dans tous les gabarits (pied de page, boutons WhatsApp)."""
    return {
        "infos_club": InfosClub.objects.first(),
        "entrainements": Entrainement.objects.all(),
    }
