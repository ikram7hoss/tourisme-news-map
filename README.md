# Carte de l'actualité du Maroc

Carte web qui place les dépêches de la MAP (Maghreb Arabe Presse) sur un globe 3D :
chaque article est rattaché à la première ville ou au premier pays cité, et une
couche de densité montre les régions dont on parle le plus.

![Capture de la carte](docs/capture.png)

## Fonctionnalités

- Globe 3D satellite qui devient une carte plate en zoomant (MapLibre GL)
- Points lumineux : rouge pour les villes, bleu pour les pays ; clic = liste des articles
- Couche de densité (estimation par noyau gaussien → GeoTIFF + PNG)
- Collecte automatique des flux RSS de la MAP (régional, économie, culture, monde)
- Détection du lieu : mots entiers, première ville citée dans le titre puis le résumé
- Légende, échelle, boussole, plein écran, bouton « retour au Maroc », coordonnées du curseur

## Technologies

Django 6, PostgreSQL, feedparser, NumPy, rasterio, matplotlib, MapLibre GL JS.

## Installation

Prérequis : Python 3.12+ et PostgreSQL.

```bash
git clone https://github.com/ikram7hoss/tourisme-news-map.git
cd tourisme-news-map
python -m venv venv
venv\Scripts\activate            # Windows (Linux/macOS : source venv/bin/activate)
pip install -r requirements.txt
```

1. Créer une base PostgreSQL nommée `tourisme_map` (utilisateur `postgres`).
2. Copier `.env.example` en `.env` et remplir les deux valeurs :
   - `SECRET_KEY` : une clé secrète Django ;
   - `DB_PASSWORD` : le mot de passe PostgreSQL.
3. Créer les tables : `python manage.py migrate`

## Données géographiques

Les fichiers de données ne sont pas dans le dépôt (dossier `data/`, ignoré par git).

| Fichier | Source | Emplacement |
|---|---|---|
| `MA.txt` (Maroc) | [GeoNames](https://download.geonames.org/export/dump/MA.zip) | `data/MA.txt` |
| `EH.txt` (Sahara) | [GeoNames](https://download.geonames.org/export/dump/EH.zip) | `data/eh/EH.txt` |
| `countries.json` | [mledoze/countries](https://github.com/mledoze/countries) | `data/pays/countries.json` |

Puis, dans cet ordre (EH.txt **après** MA.txt) :

```bash
python import_lieux.py
python import_lieux.py data/eh/EH.txt
python import_pays.py
```

## Utilisation

```bash
python manage.py collecter          # récupère les articles RSS puis recalcule la densité
python manage.py collecter --boucle # même chose toutes les heures
python manage.py densite            # recalcule seulement la couche de densité
python manage.py runserver          # carte sur http://127.0.0.1:8000/
python manage.py test actualites    # tests de la détection de lieu
```

Sous Windows, `collecter.bat` peut être lancé toutes les heures par le Planificateur de tâches.
Après une modification de la détection, `python redetecter_villes.py` recalcule le lieu
de tous les articles déjà en base.

## API

- `GET /api/lieux/` : lieux qui ont au moins un article (id, nom, type, coordonnées, nombre)
- `GET /api/lieux/<id>/articles/` : articles d'un lieu

## Sources et licences

- Actualités : [MAP – Maghreb Arabe Presse](https://www.mapnews.ma)
- Villes : [GeoNames](https://www.geonames.org) (CC BY 4.0)
- Pays : [mledoze/countries](https://github.com/mledoze/countries) (ODbL)
- Images satellite et noms de lieux : Esri, Maxar, Earthstar Geographics
