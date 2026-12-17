#!/bin/sh
# Démarrage du site chez l'hébergeur (Railway).
# Les migrations tournent ici, et non avant le déploiement, parce que la base
# SQLite est sur le disque persistant, qui n'est branché qu'au démarrage.
set -e
mkdir -p "${DJANGO_DATA_DIR:-.}/media"
python manage.py migrate --noinput
python manage.py collectstatic --noinput
exec gunicorn config.wsgi --bind "0.0.0.0:${PORT:-8000}" --workers 2 --access-logfile -
