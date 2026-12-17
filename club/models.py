from django.db import models
from django.utils import timezone


class Match(models.Model):
    adversaire = models.CharField("équipe adverse", max_length=100)
    date_heure = models.DateTimeField("date et heure")
    lieu = models.CharField("salle", max_length=150)
    domicile = models.BooleanField("à domicile", default=True)
    score_lynx = models.PositiveSmallIntegerField("score Lynx Eyes", null=True, blank=True)
    score_adversaire = models.PositiveSmallIntegerField("score adverse", null=True, blank=True)

    class Meta:
        ordering = ["date_heure"]
        verbose_name = "match"
        verbose_name_plural = "matchs"

    def __str__(self):
        return f"Lynx Eyes contre {self.adversaire}"

    @property
    def est_joue(self):
        return self.score_lynx is not None and self.score_adversaire is not None

    @property
    def resultat(self):
        if not self.est_joue:
            return ""
        if self.score_lynx > self.score_adversaire:
            return "Victoire"
        return "Défaite"


class Joueur(models.Model):
    POSTES = [
        ("meneur", "Meneur"),
        ("arriere", "Arrière"),
        ("ailier", "Ailier"),
        ("ailier_fort", "Ailier fort"),
        ("pivot", "Pivot"),
    ]

    # Groupes utilisés par les filtres de la page Équipe : ailiers forts et pivots sont des intérieurs.
    GROUPES = [
        ("meneurs", "Meneurs"),
        ("arrieres", "Arrières"),
        ("ailiers", "Ailiers"),
        ("interieurs", "Intérieurs"),
    ]
    GROUPE_DU_POSTE = {
        "meneur": "meneurs",
        "arriere": "arrieres",
        "ailier": "ailiers",
        "ailier_fort": "interieurs",
        "pivot": "interieurs",
    }

    prenom = models.CharField("prénom", max_length=50)
    nom = models.CharField("nom", max_length=50)
    numero = models.PositiveSmallIntegerField("numéro de maillot")
    poste = models.CharField("poste", max_length=20, choices=POSTES)
    taille_cm = models.PositiveSmallIntegerField("taille (cm)", null=True, blank=True)
    date_naissance = models.DateField("date de naissance", null=True, blank=True)
    joueur_du_mois = models.BooleanField("joueur du mois", default=False)

    class Meta:
        ordering = ["numero"]
        verbose_name = "joueur"
        verbose_name_plural = "joueurs"

    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.numero})"

    @property
    def age(self):
        if self.date_naissance is None:
            return None
        aujourdhui = timezone.localdate()
        anniversaire_passe = (aujourdhui.month, aujourdhui.day) >= (self.date_naissance.month, self.date_naissance.day)
        return aujourdhui.year - self.date_naissance.year - (0 if anniversaire_passe else 1)

    @property
    def groupe(self):
        return self.GROUPE_DU_POSTE.get(self.poste, "")

    @property
    def taille(self):
        if self.taille_cm is None:
            return ""
        metres = self.taille_cm // 100
        centimetres = self.taille_cm % 100
        return f"{metres},{centimetres:02d} m"


class MembreStaff(models.Model):
    prenom = models.CharField("prénom", max_length=50)
    nom = models.CharField("nom", max_length=50)
    role = models.CharField("rôle", max_length=60)
    au_club_depuis = models.PositiveSmallIntegerField("au club depuis (année)", null=True, blank=True)
    ordre = models.PositiveSmallIntegerField("ordre d'affichage", default=0)

    class Meta:
        ordering = ["ordre", "nom"]
        verbose_name = "membre du staff"
        verbose_name_plural = "membres du staff"

    def __str__(self):
        return f"{self.prenom} {self.nom}, {self.role}"


class InfosClub(models.Model):
    """Les informations générales du club. Une seule fiche, modifiable dans l'admin."""

    annee_creation = models.PositiveSmallIntegerField("année de création", null=True, blank=True)
    presentation = models.TextField("présentation en une phrase", blank=True)
    histoire = models.TextField("histoire du club", blank=True)
    salle = models.CharField("salle", max_length=150, blank=True)
    adresse = models.CharField("adresse ou quartier", max_length=200, blank=True)
    ville = models.CharField("ville", max_length=100, default="Douala")
    lien_itineraire = models.URLField("lien de l'itinéraire (Google Maps)", blank=True)
    numero_whatsapp = models.CharField(
        "numéro WhatsApp du club",
        max_length=30,
        blank=True,
        help_text="Avec l'indicatif du pays, par exemple 237 6 99 99 99 99.",
    )
    lien_chaine_whatsapp = models.URLField("lien de la chaîne WhatsApp", blank=True)
    lien_facebook = models.URLField("lien de la page Facebook", blank=True)

    class Meta:
        verbose_name = "informations du club"
        verbose_name_plural = "informations du club"

    def __str__(self):
        return "Informations du club"

    @property
    def numero_whatsapp_chiffres(self):
        return "".join(caractere for caractere in self.numero_whatsapp if caractere.isdigit())


class EtapeHistoire(models.Model):
    annee = models.PositiveSmallIntegerField("année")
    titre = models.CharField("titre", max_length=100)
    texte = models.CharField("en une phrase", max_length=255, blank=True)

    class Meta:
        ordering = ["annee"]
        verbose_name = "étape de l'histoire"
        verbose_name_plural = "étapes de l'histoire"

    def __str__(self):
        return f"{self.annee} · {self.titre}"


class Entrainement(models.Model):
    JOURS = [
        (1, "Lundi"),
        (2, "Mardi"),
        (3, "Mercredi"),
        (4, "Jeudi"),
        (5, "Vendredi"),
        (6, "Samedi"),
        (7, "Dimanche"),
    ]

    jour = models.PositiveSmallIntegerField("jour", choices=JOURS)
    heure_debut = models.TimeField("début")
    heure_fin = models.TimeField("fin")

    class Meta:
        ordering = ["jour", "heure_debut"]
        verbose_name = "entraînement"
        verbose_name_plural = "entraînements"

    def __str__(self):
        return f"{self.get_jour_display()} {self.heure_debut:%H:%M}–{self.heure_fin:%H:%M}"
