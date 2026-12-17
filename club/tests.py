from datetime import date, time, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Entrainement, EtapeHistoire, InfosClub, Joueur, Match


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

    def test_groupe_du_poste(self):
        self.assertEqual(Joueur(poste="pivot").groupe, "interieurs")
        self.assertEqual(Joueur(poste="ailier_fort").groupe, "interieurs")
        self.assertEqual(Joueur(poste="meneur").groupe, "meneurs")

    def test_filtres_seulement_pour_les_postes_presents(self):
        Joueur.objects.create(prenom="Paul", nom="Ngando", numero=10, poste="meneur")
        Joueur.objects.create(prenom="Eric", nom="Tchami", numero=15, poste="pivot")
        reponse = self.client.get(reverse("club:equipe"))
        self.assertContains(reponse, 'data-groupe="meneurs" aria-pressed="false">Meneurs')
        self.assertContains(reponse, 'data-groupe="interieurs" aria-pressed="false">Intérieurs')
        self.assertNotContains(reponse, ">Arrières<")
        self.assertContains(reponse, "filtres-poste.js")

    def test_pas_de_filtres_avec_un_seul_poste(self):
        Joueur.objects.create(prenom="Paul", nom="Ngando", numero=10, poste="meneur")
        reponse = self.client.get(reverse("club:equipe"))
        self.assertNotContains(reponse, "filtres-poste")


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


class PageClubTests(TestCase):
    def test_page_club_sans_infos(self):
        reponse = self.client.get(reverse("club:club"))
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "L'histoire du club sera racontée ici bientôt.")
        self.assertContains(reponse, "Le numéro WhatsApp du club sera indiqué ici bientôt.")
        self.assertNotContains(reponse, "formulaire-whatsapp")

    def test_page_club_avec_infos(self):
        InfosClub.objects.create(
            annee_creation=2015,
            histoire="Tout a commencé sur un terrain de quartier.",
            salle="Salle du Littoral",
            numero_whatsapp="+237 6 99 00 11 22",
        )
        EtapeHistoire.objects.create(annee=2015, titre="Création du club")
        Entrainement.objects.create(jour=2, heure_debut=time(18, 0), heure_fin=time(20, 0))

        reponse = self.client.get(reverse("club:club"))
        self.assertContains(reponse, "Depuis 2015")
        self.assertContains(reponse, "Création du club")
        self.assertContains(reponse, "Mardi")
        self.assertContains(reponse, "18h00")
        self.assertContains(reponse, 'data-numero="237699001122"')

    def test_pied_de_page_utilise_les_infos(self):
        InfosClub.objects.create(
            salle="Salle du Littoral",
            lien_facebook="https://www.facebook.com/exemple",
        )
        reponse = self.client.get(reverse("club:accueil"))
        self.assertContains(reponse, "Salle du Littoral, Douala")
        self.assertContains(reponse, "https://www.facebook.com/exemple")
        self.assertNotContains(reponse, "Chaîne WhatsApp")

    def test_numero_whatsapp_garde_les_chiffres(self):
        infos = InfosClub(numero_whatsapp="+237 6 99-00 11 22")
        self.assertEqual(infos.numero_whatsapp_chiffres, "237699001122")

    def test_admin_une_seule_fiche(self):
        User.objects.create_superuser("admin", "admin@example.com", "motdepasse")
        self.client.login(username="admin", password="motdepasse")
        adresse = reverse("admin:club_infosclub_add")
        self.assertEqual(self.client.get(adresse).status_code, 200)
        InfosClub.objects.create()
        self.assertEqual(self.client.get(adresse).status_code, 403)
