"""Importe les pays du monde comme lieux de type "pays".

Données : data/pays/countries.json, projet mledoze/countries (licence ODbL)
https://github.com/mledoze/countries
"""
import json
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from actualites.models import Lieu

# Capitales dont le nom français diffère du nom anglais du fichier,
# plus quelques grandes villes souvent citées par la MAP (code pays ISO)
VILLES_FR = {
    "CN": ["Pékin"], "GB": ["Londres"], "RU": ["Moscou"],
    "US": ["Washington", "New York"], "BE": ["Bruxelles"], "EG": ["Le Caire"],
    "DZ": ["Alger"], "PT": ["Lisbonne"], "PL": ["Varsovie"], "SA": ["Riyad"],
    "AE": ["Abou Dhabi", "Dubaï"], "OM": ["Mascate"], "LB": ["Beyrouth"],
    "SY": ["Damas"], "IQ": ["Bagdad"], "IR": ["Téhéran"], "GR": ["Athènes"],
    "AT": ["Vienne"], "DK": ["Copenhague"], "NL": ["La Haye", "Amsterdam"],
    "KR": ["Séoul"], "IN": ["New Delhi"], "CH": ["Berne", "Genève"],
    "KW": ["Koweït"], "PS": ["Jérusalem", "Ramallah", "Gaza"],
    "CA": ["Ottawa", "Montréal"], "ES": ["Séville"], "IT": ["Rome"],
    "TR": ["Istanbul"], "BR": ["Brasilia"], "MX": ["Mexico"],
    "ET": ["Addis-Abeba"], "CI": ["Abidjan"], "ZA": ["Pretoria", "Le Cap"],
    "TN": ["Carthage"],
}

# MA : le Maroc existe déjà (point par défaut).
# EH : territoire déjà couvert par les villes GeoNames, pas de point séparé.
IGNORES = {"MA", "EH"}

with open("data/pays/countries.json", encoding="utf-8") as fichier:
    pays = json.load(fichier)

ajoutes = 0
for p in pays:
    if p["cca2"] in IGNORES:
        continue

    nom_fr = p["translations"]["fra"]["common"]
    # Alias : la capitale (ex. Nouakchott -> Mauritanie) + noms français.
    # Capitales seulement pour les pays indépendants : celle de La Réunion
    # (Saint-Denis) capterait les articles sur Saint-Denis en France.
    capitales = []
    if p["independent"]:
        capitales = [c.replace(" D.C.", "") for c in p.get("capital", [])]
    alias = capitales + VILLES_FR.get(p["cca2"], [])

    _, cree = Lieu.objects.update_or_create(
        nom_fr=nom_fr,
        type="pays",
        defaults={
            "nom_ar": p["translations"]["ara"]["common"],
            "alias": ",".join(alias),
            "latitude": p["latlng"][0],
            "longitude": p["latlng"][1],
        },
    )
    ajoutes += cree

print(ajoutes, "pays ajoutés,", Lieu.objects.filter(type="pays").count(), "pays en base")
