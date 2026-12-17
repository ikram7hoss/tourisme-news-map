import os
import re
import django
from datetime import datetime, timezone

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

import feedparser
from actualites.models import Lieu, Article

flux = feedparser.parse("https://mapnews.ma/fr/actualites/regional/rss")
villes = Lieu.objects.all()
maroc, _ = Lieu.objects.get_or_create(
    nom_fr="Maroc",
    defaults={"type": "pays", "latitude": 31.8, "longitude": -7.1},
)

for entree in flux.entries:
    texte = re.sub(r"<[^>]+>", " ", entree.summary)

    ville_trouvee = None
    for ville in villes:
        noms = [ville.nom_fr] + ville.alias.split(",")
        if any(len(n) >= 4 and n in entree.title for n in noms):
            ville_trouvee = ville
            break

    if ville_trouvee is None:
        ville_trouvee = maroc

    Article.objects.update_or_create(
        lien=entree.link,
        defaults={
            "titre": entree.title,
            "resume": texte,
            "date_publication": datetime(*entree.published_parsed[:6], tzinfo=timezone.utc),
            "ou": ville_trouvee,
        },
    )

print(Article.objects.count(), "articles en base")