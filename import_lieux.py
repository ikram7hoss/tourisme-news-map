import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from actualites.models import Lieu

ajoutees = 0
mises_a_jour = 0
with open("data/MA.txt", encoding="utf-8") as fichier:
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