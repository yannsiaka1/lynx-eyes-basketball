from django.test import TestCase
from django.utils import timezone

from .models import Match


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
