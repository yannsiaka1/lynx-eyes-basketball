from datetime import date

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
