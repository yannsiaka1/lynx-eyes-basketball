from django.contrib import admin

from .models import Match


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ["adversaire", "date_heure", "lieu", "domicile", "score_lynx", "score_adversaire"]
    list_filter = ["domicile"]
    search_fields = ["adversaire"]
