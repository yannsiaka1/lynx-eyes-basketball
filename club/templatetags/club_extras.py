from django import template

register = template.Library()


@register.filter
def fcfa(montant):
    """Écrit un montant à la française : 25000 devient « 25 000 FCFA »."""
    try:
        montant = int(montant)
    except (TypeError, ValueError):
        return ""
    return f"{montant:,}".replace(",", "\u00a0") + "\u00a0FCFA"
