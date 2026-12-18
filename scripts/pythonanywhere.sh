#!/bin/sh
# Installation et mise à jour du site sur PythonAnywhere.
#
# À lancer dans une console Bash PythonAnywhere, depuis le dossier du projet :
#   sh scripts/pythonanywhere.sh
#
# Le script prépare l'environnement Python, crée le fichier .env la première fois
# (avec une clé secrète neuve), applique les migrations, rassemble les fichiers
# statiques et écrit le fichier WSGI de l'application web s'il la trouve.
# Il peut être relancé sans risque après chaque « git pull ».
set -e
cd "$(dirname "$0")/.."
projet="$(pwd)"
utilisateur="${USER:-$(whoami)}"
adresse="${utilisateur}.pythonanywhere.com"

# Django 6.1 demande Python 3.12 ou plus récent
if [ ! -d .venv ]; then
    for version in python3.13 python3.12; do
        if command -v "$version" > /dev/null 2>&1; then
            "$version" -m venv .venv
            break
        fi
    done
    if [ ! -d .venv ]; then
        echo "Python 3.12 ou 3.13 introuvable sur ce compte." >&2
        exit 1
    fi
fi
. .venv/bin/activate
echo "Python utilisé : $(python --version)"

# --no-cache-dir : le compte gratuit n'a que 512 Mio de disque
python -m pip install --quiet --no-cache-dir -r requirements.txt

if [ ! -f .env ]; then
    cle="$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')"
    cat > .env <<FIN
# Réglages du site en ligne, créés par scripts/pythonanywhere.sh.
# Ce fichier n'est jamais versionné : il contient la clé secrète.
DJANGO_SECRET_KEY=${cle}
DJANGO_ALLOWED_HOSTS=${adresse}
DJANGO_CSRF_TRUSTED_ORIGINS=https://${adresse}
# PythonAnywhere fait lui-même la redirection vers HTTPS (option Force HTTPS de l'onglet Web)
DJANGO_SECURE_SSL_REDIRECT=0
# Django sert les photos envoyées depuis l'admin
DJANGO_SERVE_MEDIA=1
FIN
    chmod 600 .env
    echo "Fichier .env créé pour ${adresse}."
fi

mkdir -p media
python manage.py migrate --noinput
python manage.py collectstatic --noinput
python manage.py check --deploy --fail-level ERROR

wsgi="/var/www/${utilisateur}_pythonanywhere_com_wsgi.py"
if [ -f "$wsgi" ]; then
    cat > "$wsgi" <<FIN
# Fichier WSGI écrit par scripts/pythonanywhere.sh (projet Lynx Eyes Basketball).
import os
import sys

chemin = "${projet}"
if chemin not in sys.path:
    sys.path.insert(0, chemin)

os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
FIN
    echo "Fichier WSGI mis à jour : ${wsgi}"
else
    echo "Pas encore d'application web ${adresse} : créez-la dans l'onglet Web, puis relancez ce script."
fi

echo
echo "Terminé. Dans l'onglet Web :"
echo "  - Virtualenv : ${projet}/.venv"
echo "  - Force HTTPS : activé"
echo "  - puis le bouton Reload."
