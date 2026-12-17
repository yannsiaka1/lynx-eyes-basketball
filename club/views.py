from django.shortcuts import render
from django.utils import timezone

from .models import Joueur, Match, MembreStaff


def accueil(request):
    return render(request, "club/accueil.html")


def matchs(request):
    prochain = Match.objects.filter(date_heure__gte=timezone.now()).first()
    contexte = {
        "prochain": prochain,
        "matchs": Match.objects.all(),
    }
    return render(request, "club/matchs.html", contexte)


def equipe(request):
    joueurs = Joueur.objects.all()
    staff = MembreStaff.objects.all()

    ages = [joueur.age for joueur in joueurs if joueur.age is not None]
    age_moyen = round(sum(ages) / len(ages)) if ages else None

    contexte = {
        "joueurs": joueurs,
        "staff": staff,
        "age_moyen": age_moyen,
        "joueur_du_mois": joueurs.filter(joueur_du_mois=True).first(),
    }
    return render(request, "club/equipe.html", contexte)
