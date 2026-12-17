import os
import re
import html
import django
from datetime import datetime, timezone

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

import feedparser
from actualites.models import Lieu, Article
from actualites.detection import DetecteurVille

flux = feedparser.parse("https://mapnews.ma/fr/actualites/regional/rss")
detecteur = DetecteurVille()
maroc, _ = Lieu.objects.get_or_create(
    nom_fr="Maroc",
    defaults={"type": "pays", "latitude": 31.8, "longitude": -7.1},
)

for entree in flux.entries:
    # Retire les balises HTML et décode les entités (&nbsp;...)
    texte = html.unescape(re.sub(r"<[^>]+>", " ", entree.summary))

    # Première ville citée dans le titre, sinon dans le résumé, sinon le Maroc
    ville_trouvee = detecteur.trouver(entree.title, texte) or maroc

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
