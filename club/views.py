from django.shortcuts import render


def accueil(request):
    return render(request, "club/accueil.html")

# Create your views here.
