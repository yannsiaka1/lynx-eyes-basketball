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
