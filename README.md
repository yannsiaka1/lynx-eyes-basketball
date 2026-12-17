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
| `/equipe/` | Équipe | Staff, effectif, joueur du mois |

## Tests

```
python manage.py test club
```
