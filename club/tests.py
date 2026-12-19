import os
import shutil
import tempfile
from datetime import date, time, timedelta
from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import (
    Besoin,
    Entrainement,
    EtapeHistoire,
    InfosClub,
    Joueur,
    Match,
    OffrePartenaire,
    Parrain,
    Partenaire,
)
from .templatetags.club_extras import fcfa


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


class GabaritCommunTests(TestCase):
    def test_menu_marque_la_page_courante(self):
        reponse = self.client.get(reverse("club:matchs"))
        self.assertContains(reponse, 'href="%s" aria-current="page">Matchs' % reverse("club:matchs"))
        self.assertNotContains(reponse, 'aria-current="page">Équipe')

    def test_barre_du_haut_et_pied_de_page(self):
        reponse = self.client.get(reverse("club:club"))
        self.assertContains(reponse, 'aria-controls="menu-principal"')
        self.assertContains(reponse, "club/img/ecusson.svg")
        self.assertContains(reponse, "club/js/site.js")
        self.assertContains(reponse, "Prêt à porter")
        self.assertContains(reponse, "Retour en haut")

    def test_accueil_reprend_le_bandeau_de_la_maquette(self):
        reponse = self.client.get(reverse("club:accueil"))
        self.assertContains(reponse, 'class="page-accueil"')
        self.assertContains(reponse, 'class="hero-ecusson"')
        self.assertContains(reponse, 'class="bouton-contour-fonce"', count=3)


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


class PageSoutenirTests(TestCase):
    def test_page_soutenir_vide(self):
        reponse = self.client.get(reverse("club:soutenir"))
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "Les besoins de la saison seront affichés ici bientôt.")
        self.assertNotContains(reponse, "Ils soutiennent les Lynx")

    def test_pourcentage_du_besoin(self):
        self.assertEqual(Besoin(montant=40000, montant_recu=10000).pourcentage, 25)
        self.assertEqual(Besoin(montant=40000, montant_recu=50000).pourcentage, 100)
        self.assertTrue(Besoin(montant=40000, montant_recu=40000).est_finance)

    def test_montant_en_fcfa(self):
        self.assertEqual(fcfa(25000), "25\u00a0000\u00a0FCFA")

    def test_boutons_ouvrent_whatsapp(self):
        InfosClub.objects.create(numero_whatsapp="237 600 00 00 00")
        Besoin.objects.create(titre="Une licence", montant=25000, montant_recu=15000)
        OffrePartenaire.objects.create(nom="Partenaire", montant_minimum=100000, avantages="Ton logo.")
        reponse = self.client.get(reverse("club:soutenir"))
        self.assertContains(reponse, "60 % financé")
        self.assertContains(reponse, "https://wa.me/237600000000?text=Bonjour%2C%20je%20souhaite%20parrainer%20%3A%20Une%20licence.")
        self.assertContains(reponse, "En parler sur WhatsApp")

    def test_sans_numero_les_boutons_menent_au_contact(self):
        Besoin.objects.create(titre="Une licence", montant=25000)
        reponse = self.client.get(reverse("club:soutenir"))
        self.assertNotContains(reponse, "wa.me")
        self.assertContains(reponse, reverse("club:club") + "#contact")

    def test_besoin_finance_et_remerciements(self):
        Besoin.objects.create(titre="Un lot de ballons", montant=30000, montant_recu=30000)
        Partenaire.objects.create(nom="Boulangerie du Port")
        for nom in ["Awa", "Paul", "Nadia"]:
            Parrain.objects.create(nom_affiche=nom)
        reponse = self.client.get(reverse("club:soutenir"))
        self.assertContains(reponse, "Financé, merci !")
        self.assertNotContains(reponse, "Je parraine")
        self.assertContains(reponse, "grâce à 4 personnes et entreprises")
        self.assertContains(reponse, "Boulangerie du Port")
        self.assertContains(reponse, "merci à nos 3 parrains : Awa, Paul et Nadia.")


def image_de_test(nom="photo.png"):
    """Fabrique une petite image PNG en mémoire, comme si on l'envoyait depuis l'admin."""
    from PIL import Image

    tampon = BytesIO()
    Image.new("RGB", (6, 8), "#0B213E").save(tampon, format="PNG")
    return SimpleUploadedFile(nom, tampon.getvalue(), content_type="image/png")


class PhotosTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Les images envoyées pendant les tests vont dans un dossier temporaire, effacé à la fin.
        cls.dossier_media = tempfile.mkdtemp()
        cls.reglages = override_settings(MEDIA_ROOT=cls.dossier_media)
        cls.reglages.enable()

    @classmethod
    def tearDownClass(cls):
        cls.reglages.disable()
        shutil.rmtree(cls.dossier_media, ignore_errors=True)
        super().tearDownClass()

    def test_carte_avec_et_sans_photo(self):
        Joueur.objects.create(prenom="Paul", nom="Ngando", numero=10, poste="meneur", photo=image_de_test())
        Joueur.objects.create(prenom="Eric", nom="Tchami", numero=15, poste="pivot")
        reponse = self.client.get(reverse("club:equipe"))
        self.assertContains(reponse, 'src="/media/joueurs/photo', count=1)
        self.assertContains(reponse, 'alt="Paul Ngando"')
        self.assertContains(reponse, 'class="maillot avec-photo"', count=1)

    def test_logo_du_partenaire(self):
        Partenaire.objects.create(nom="Boulangerie du Port", logo=image_de_test("logo.png"))
        Partenaire.objects.create(nom="Garage Central")
        reponse = self.client.get(reverse("club:soutenir"))
        self.assertContains(reponse, 'src="/media/partenaires/logo')
        self.assertContains(reponse, 'alt="Boulangerie du Port"')
        self.assertContains(reponse, "Garage Central")


class ReglagesTests(TestCase):
    """Les réglages sont lus au démarrage : chaque cas tourne dans un processus séparé."""

    def lire_reglages(self, variables):
        import json
        import os
        import subprocess
        import sys

        from django.conf import settings

        env = {
            nom: valeur
            for nom, valeur in os.environ.items()
            if not nom.startswith("DJANGO_")
        }
        # Par défaut, aucun fichier .env : le test ne dépend pas de la machine
        env["DJANGO_ENV_FILE"] = os.path.join(str(settings.BASE_DIR), "fichier-absent.env")
        env.update(variables)
        env["DJANGO_SETTINGS_MODULE"] = "config.settings"
        code = (
            "import json, django; django.setup(); "
            "from django.conf import settings as s; from django.urls import resolve, Resolver404\n"
            "try:\n    resolve('/media/joueurs/photo.png'); medias = True\n"
            "except Resolver404:\n    medias = False\n"
            "print(json.dumps({'debug': s.DEBUG, 'hosts': s.ALLOWED_HOSTS, "
            "'cle': s.SECRET_KEY, 'cookies_securises': getattr(s, 'SESSION_COOKIE_SECURE', False), "
            "'base': str(s.DATABASES['default']['NAME']), 'medias_root': str(s.MEDIA_ROOT), "
            "'medias_servis': medias}))"
        )
        sortie = subprocess.run(
            [sys.executable, "-c", code],
            cwd=settings.BASE_DIR,
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        return json.loads(sortie.stdout)

    def test_sans_cle_le_site_est_en_mode_developpement(self):
        reglages = self.lire_reglages({})
        self.assertTrue(reglages["debug"])
        self.assertTrue(reglages["medias_servis"])
        self.assertIn("localhost", reglages["hosts"])
        self.assertFalse(reglages["cookies_securises"])

    def test_avec_cle_le_site_est_en_mode_production(self):
        reglages = self.lire_reglages({
            "DJANGO_SECRET_KEY": "une-vraie-cle-secrete-pour-le-test",
            "DJANGO_ALLOWED_HOSTS": "lynx.example.com, www.lynx.example.com",
        })
        self.assertFalse(reglages["debug"])
        self.assertEqual(reglages["hosts"], ["lynx.example.com", "www.lynx.example.com"])
        self.assertEqual(reglages["cle"], "une-vraie-cle-secrete-pour-le-test")
        self.assertTrue(reglages["cookies_securises"])

    def test_le_fichier_env_fait_passer_en_production(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, ".env")
            with open(chemin, "w", encoding="utf-8") as fichier:
                fichier.write(
                    "# commentaire ignoré\n"
                    "\n"
                    "DJANGO_SECRET_KEY=cle#avec=signes$speciaux\n"
                    'DJANGO_ALLOWED_HOSTS="lynx.pythonanywhere.com"\n'
                )
            reglages = self.lire_reglages({"DJANGO_ENV_FILE": chemin})
        self.assertFalse(reglages["debug"])
        self.assertEqual(reglages["cle"], "cle#avec=signes$speciaux")
        self.assertEqual(reglages["hosts"], ["lynx.pythonanywhere.com"])

    def test_une_variable_d_environnement_l_emporte_sur_le_fichier_env(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, ".env")
            with open(chemin, "w", encoding="utf-8") as fichier:
                fichier.write("DJANGO_SECRET_KEY=cle-du-fichier\nDJANGO_ALLOWED_HOSTS=fichier.example.com\n")
            reglages = self.lire_reglages({
                "DJANGO_ENV_FILE": chemin,
                "DJANGO_ALLOWED_HOSTS": "environnement.example.com",
            })
        self.assertEqual(reglages["cle"], "cle-du-fichier")
        self.assertEqual(reglages["hosts"], ["environnement.example.com"])

    def test_en_production_les_photos_ne_sont_servies_que_sur_demande(self):
        reglages = self.lire_reglages({
            "DJANGO_SECRET_KEY": "une-vraie-cle-secrete-pour-le-test",
            "DJANGO_ALLOWED_HOSTS": "lynx.example.com",
        })
        self.assertFalse(reglages["medias_servis"])

    def test_le_disque_persistant_recoit_la_base_et_les_photos(self):
        import tempfile
        from pathlib import Path

        dossier = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, dossier, ignore_errors=True)
        reglages = self.lire_reglages({
            "DJANGO_SECRET_KEY": "une-vraie-cle-secrete-pour-le-test",
            "DJANGO_ALLOWED_HOSTS": "lynx.example.com",
            "DJANGO_DATA_DIR": dossier,
            "DJANGO_SERVE_MEDIA": "1",
        })
        self.assertEqual(Path(reglages["base"]), Path(dossier) / "db.sqlite3")
        self.assertEqual(Path(reglages["medias_root"]), Path(dossier) / "media")
        self.assertTrue(reglages["medias_servis"])
