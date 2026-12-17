"""Collecte des flux RSS de la MAP.

    python manage.py collecter            # une seule collecte
    python manage.py collecter --boucle   # une collecte toutes les heures
"""
import html
import re
import time
from datetime import datetime, timezone

import feedparser
from django.core.management import call_command
from django.core.management.base import BaseCommand

from actualites.detection import DetecteurVille
from actualites.models import Article, Lieu

# Rubriques collectées : https://mapnews.ma/fr/actualites/<rubrique>/rss
RUBRIQUES = ["regional", "economie", "culture", "monde"]
URL_FLUX = "https://mapnews.ma/fr/actualites/{}/rss"
INTERVALLE = 3600  # secondes entre deux collectes en mode --boucle


def nettoyer(texte_html):
    """Retire les balises HTML et décode les entités (&nbsp;...)."""
    texte = html.unescape(re.sub(r"<[^>]+>", " ", texte_html))
    return re.sub(r"\s+", " ", texte).strip()


class Command(BaseCommand):
    help = "Collecte les flux RSS de la MAP et rattache chaque article à une ville"

    def add_arguments(self, parser):
        parser.add_argument("--boucle", action="store_true",
                            help="relance la collecte toutes les heures")

    def handle(self, *args, **options):
        while True:
            self.collecter()
            if not options["boucle"]:
                break
            self.stdout.write(f"Prochaine collecte dans {INTERVALLE // 60} min")
            time.sleep(INTERVALLE)

    def collecter(self):
        # Rechargé à chaque collecte pour prendre en compte les nouveaux lieux
        detecteur = DetecteurVille()
        maroc, _ = Lieu.objects.get_or_create(
            nom_fr="Maroc",
            defaults={"type": "pays", "latitude": 31.8, "longitude": -7.1},
        )

        for rubrique in RUBRIQUES:
            flux = feedparser.parse(URL_FLUX.format(rubrique))
            if flux.bozo and not flux.entries:
                # Un flux en panne ne doit pas bloquer les autres
                self.stderr.write(f"{rubrique} : flux illisible ({flux.bozo_exception})")
                continue

            nouveaux = 0
            for entree in flux.entries:
                resume = nettoyer(entree.get("summary", ""))
                ville = detecteur.trouver(entree.title, resume) or maroc
                date = entree.get("published_parsed")
                date = datetime(*date[:6], tzinfo=timezone.utc) if date else datetime.now(timezone.utc)

                _, cree = Article.objects.update_or_create(
                    lien=entree.link,
                    defaults={
                        "titre": entree.title,
                        "resume": resume,
                        "date_publication": date,
                        "ou": ville,
                        "categorie": rubrique,
                    },
                )
                nouveaux += cree

            self.stdout.write(f"{rubrique} : {len(flux.entries)} articles lus, {nouveaux} nouveaux")

        heure = datetime.now().strftime("%d/%m/%Y %H:%M")
        self.stdout.write(self.style.SUCCESS(f"[{heure}] {Article.objects.count()} articles en base"))

        # Recalcule la carte de densité avec les nouveaux articles
        call_command("densite")
