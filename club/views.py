from django.shortcuts import render
from django.utils import timezone

from .models import Match


def accueil(request):
    return render(request, "club/accueil.html")


def matchs(request):
    prochain = Match.objects.filter(date_heure__gte=timezone.now()).first()
    contexte = {
        "prochain": prochain,
        "matchs": Match.objects.all(),
    }
    return render(request, "club/matchs.html", contexte)
