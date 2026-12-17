"""Importe les villes de plus de 5000 habitants d'un fichier GeoNames.

    python import_lieux.py                    # data/MA.txt (par défaut)
    python import_lieux.py data/eh/EH.txt     # Laâyoune, Dakhla...

Les lieux sont identifiés par leur nom : un nom présent dans les deux
fichiers est écrasé par le dernier import. MA.txt contient un « Dakhla »
près d'Agadir : toujours importer EH.txt APRÈS MA.txt pour garder la
grande ville de Dakhla.
"""
import os
import sys
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from actualites.models import Lieu

ajoutees = 0
mises_a_jour = 0
# Fichier donné en argument, sinon data/MA.txt
chemin = sys.argv[1] if len(sys.argv) > 1 else "data/MA.txt"

with open(chemin, encoding="utf-8") as fichier:
    for ligne in fichier:
        c = ligne.split("\t")
        if c[6] != "P" or int(c[14]) < 5000:
            continue
        _, cree = Lieu.objects.update_or_create(
            nom_fr=c[1],
            defaults={
                "type": "ville",
                "latitude": float(c[4]),
                "longitude": float(c[5]),
                "alias": c[3],
            },
        )
        if cree:
            ajoutees += 1
        else:
            mises_a_jour += 1

print(ajoutees, "ajoutées,", mises_a_jour, "mises à jour")