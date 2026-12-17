from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Joueur, Match


class MatchTests(TestCase):
    def test_victoire(self):
        match = Match(adversaire="A", date_heure=timezone.now(), lieu="X", score_lynx=70, score_adversaire=60)
        self.assertEqual(match.resultat, "Victoire")

    def test_defaite(self):
        match = Match(adversaire="A", date_heure=timezone.now(), lieu="X", score_lynx=55, score_adversaire=60)
        self.assertEqual(match.resultat, "Défaite")

    def test_pas_encore_joue(self):
        match = Match(adversaire="A", date_heure=timezone.now(), lieu="X")
        self.assertFalse(match.est_joue)
        self.assertEqual(match.resultat, "")


class JoueurTests(TestCase):
    def test_taille_en_metres(self):
        joueur = Joueur(prenom="A", nom="B", numero=7, poste="pivot", taille_cm=192)
        self.assertEqual(joueur.taille, "1,92 m")

    def test_age_avant_et_apres_anniversaire(self):
        aujourdhui = timezone.localdate()
        ne_aujourdhui = Joueur(prenom="A", nom="B", numero=7, poste="pivot",
                               date_naissance=date(aujourdhui.year - 20, aujourdhui.month, aujourdhui.day))
        self.assertEqual(ne_aujourdhui.age, 20)

    def test_page_equipe(self):
        Joueur.objects.create(prenom="Paul", nom="Ngando", numero=10, poste="meneur", joueur_du_mois=True)
        reponse = self.client.get(reverse("club:equipe"))
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "Paul Ngando")
        self.assertContains(reponse, "Joueur du mois")


class AccueilTests(TestCase):
    def test_accueil_sans_donnees(self):
        reponse = self.client.get(reverse("club:accueil"))
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "Le prochain match sera annoncé ici.")
        self.assertNotContains(reponse, "Dernier résultat")

    def test_accueil_avec_matchs(self):
        maintenant = timezone.now()
        Match.objects.create(adversaire="Douala Kings", date_heure=maintenant + timedelta(days=3), lieu="Salle A")
        Match.objects.create(adversaire="Moungo Zone", date_heure=maintenant - timedelta(days=3), lieu="Salle A",
                             score_lynx=85, score_adversaire=75)
        Match.objects.create(adversaire="Wouri", date_heure=maintenant - timedelta(days=10), lieu="Salle B",
                             score_lynx=60, score_adversaire=70)

        reponse = self.client.get(reverse("club:accueil"))

        self.assertContains(reponse, "Douala Kings")
        self.assertContains(reponse, "data-debut=")
        self.assertContains(reponse, "Moungo Zone")
        self.assertEqual(reponse.context["dernier"].adversaire, "Moungo Zone")
        chiffres = dict((libelle, valeur) for valeur, libelle in reponse.context["chiffres"])
        self.assertEqual(chiffres["victoires"], 1)
        self.assertEqual(chiffres["matchs joués"], 2)
