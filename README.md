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

## Tests

```
python manage.py test club
```
