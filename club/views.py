from urllib.parse import quote

from django.db.models import F
from django.shortcuts import render
from django.utils import timezone

from .models import (
    Besoin,
    EtapeHistoire,
    InfosClub,
    Joueur,
    Match,
    MembreStaff,
    OffrePartenaire,
    Parrain,
    Partenaire,
)


def accueil(request):
    maintenant = timezone.now()
    matchs_joues = Match.objects.filter(
        date_heure__lte=maintenant,
        score_lynx__isnull=False,
        score_adversaire__isnull=False,
    )

    contexte = {
        "prochain": Match.objects.filter(date_heure__gte=maintenant).first(),
        "dernier": matchs_joues.order_by("-date_heure").first(),
        "joueurs": Joueur.objects.all()[:5],
        "chiffres": [
            (Joueur.objects.count(), "joueurs dans l'effectif"),
            (matchs_joues.filter(score_lynx__gt=F("score_adversaire")).count(), "victoires"),
            (matchs_joues.count(), "matchs joués"),
            (MembreStaff.objects.count(), "membres du staff"),
        ],
    }
    return render(request, "club/accueil.html", contexte)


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
        "groupes": [
            (code, nom)
            for code, nom in Joueur.GROUPES
            if any(joueur.groupe == code for joueur in joueurs)
        ],
    }
    return render(request, "club/equipe.html", contexte)


def club(request):
    contexte = {
        "etapes": EtapeHistoire.objects.all(),
    }
    return render(request, "club/club.html", contexte)


def lien_whatsapp(infos, texte):
    """Lien qui ouvre WhatsApp avec le texte déjà écrit, ou None sans numéro du club."""
    if infos is None or not infos.numero_whatsapp_chiffres:
        return None
    return f"https://wa.me/{infos.numero_whatsapp_chiffres}?text={quote(texte)}"


def soutenir(request):
    infos = InfosClub.objects.first()

    besoins = list(Besoin.objects.all())
    for besoin in besoins:
        besoin.lien = lien_whatsapp(infos, f"Bonjour, je souhaite parrainer : {besoin.titre}.")

    offres = list(OffrePartenaire.objects.all())
    for offre in offres:
        offre.lien = lien_whatsapp(infos, f"Bonjour, notre entreprise est intéressée par l'offre {offre.nom}.")

    partenaires = Partenaire.objects.all()
    parrains = Parrain.objects.all()

    contexte = {
        "besoins": besoins,
        "besoins_finances": sum(1 for besoin in besoins if besoin.est_finance),
        "soutiens": partenaires.count() + parrains.count(),
        "offres": offres,
        "partenaires": partenaires,
        "parrains": parrains,
    }
    return render(request, "club/soutenir.html", contexte)
