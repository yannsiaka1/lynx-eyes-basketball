from django.db import models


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
