# Lynx Eyes Basketball

Site web du club de basket-ball Lynx Eyes, à Douala. Il met le club en avant et aide les jeunes joueurs et les partenaires à nous découvrir et à nous contacter.

## Stack

- Python 3.14
- Django 6.1

## Lancer le projet sous Windows

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Le site s'ouvre sur http://127.0.0.1:8000/. Pour saisir les matchs, les joueurs et le staff, créez un compte avec `python manage.py createsuperuser`, puis ouvrez http://127.0.0.1:8000/admin/.

## Pages

| Adresse | Page | Données affichées |
| --- | --- | --- |
| `/` | Accueil | Prochain match avec compte à rebours, dernier résultat, cinq joueurs, chiffres du club |
| `/matchs/` | Matchs | Prochain match, calendrier et résultats |
| `/equipe/` | Équipe | Staff, effectif avec filtres par poste, joueur du mois |
| `/club/` | Le club | Présentation, histoire, valeurs, salle et entraînements, formulaire WhatsApp |
| `/soutenir/` | Soutenir | Besoins à parrainer avec leur jauge, offres partenaires, partenaires et parrains |

Les informations du club (année de création, histoire, salle, numéro WhatsApp, liens) se remplissent dans l'admin, rubrique « Informations du club ». Il n'y a qu'une seule fiche. Les étapes de l'histoire et les entraînements ont leur propre rubrique. Le pied de page de toutes les pages reprend la salle, les horaires et les liens.

Sur la page Soutenir, les montants se saisissent en FCFA dans l'admin. Pour faire avancer une jauge, modifiez « montant déjà reçu » directement dans la liste des besoins. Les boutons ouvrent WhatsApp avec un message déjà écrit quand le numéro du club est rempli, sinon ils mènent au formulaire de contact. Le site ne reçoit aucun paiement. Avant d'ajouter un parrain, demandez-lui sous quel nom il veut apparaître.

Les photos des joueurs et les logos des partenaires s'envoient depuis l'admin. Ils sont rangés dans le dossier `media/`, qui n'est pas suivi par Git. Sans photo, la carte du joueur affiche son numéro, et sans logo, le partenaire est affiché par son nom. Les images demandent la bibliothèque Pillow, listée dans `requirements.txt`.

## Mise en ligne

En local, rien ne change : sans réglage particulier, le site tourne en mode développement.

Le site passe en mode production dès que la variable d'environnement `DJANGO_SECRET_KEY` est définie chez l'hébergeur. DEBUG est alors coupé, les cookies ne circulent qu'en HTTPS et les fichiers CSS, JS et images sont servis par WhiteNoise. Le fichier `.env.exemple` liste les variables à définir. Les deux indispensables sont :

- `DJANGO_SECRET_KEY` : une clé neuve, générée avec la commande indiquée dans `.env.exemple`. L'ancienne clé a été visible dans le dépôt public, elle ne doit pas servir.
- `DJANGO_ALLOWED_HOSTS` : l'adresse du site, par exemple `lynxeyes.example.com`.

Avant chaque mise en ligne :

```
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py check --deploy
```

`check --deploy` signale encore deux avertissements sur HSTS (sous-domaines et préchargement). Ils sont volontaires tant que l'adresse définitive et le HTTPS ne sont pas confirmés.

Les photos envoyées depuis l'admin (`media/`) ne sont pas servies par WhiteNoise. Avec `DJANGO_SERVE_MEDIA=1`, Django les sert lui-même, ce qui suffit pour le trafic d'un site de club.

### Sur Railway

Le site est hébergé sur Railway, formule gratuite. Le fichier `railway.json` lance `scripts/demarrer.sh`, qui applique les migrations, rassemble les fichiers statiques et démarre le serveur gunicorn.

La base SQLite et les photos vivent sur un volume Railway, branché sur `/data`. Sans volume, elles seraient effacées à chaque redéploiement. Variables à définir sur le service :

| Variable | Valeur |
| --- | --- |
| `DJANGO_SECRET_KEY` | une clé neuve |
| `DJANGO_ALLOWED_HOSTS` | l'adresse en `.up.railway.app` du service |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | la même adresse, avec `https://` devant |
| `DJANGO_DATA_DIR` | `/data` |
| `DJANGO_SERVE_MEDIA` | `1` |

En formule gratuite, le site s'endort après quelques minutes sans visite et met quelques secondes à se réveiller.

## Tests

```
python manage.py test club
```
