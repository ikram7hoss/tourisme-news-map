"""Recalcule la ville de tous les articles déjà en base
(à lancer après une modification de la détection ou des alias)."""
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from actualites.models import Lieu, Article
from actualites.detection import DetecteurVille

detecteur = DetecteurVille()
maroc = Lieu.objects.get(nom_fr="Maroc", type="pays")

modifies = 0
for article in Article.objects.all():
    ville = detecteur.trouver(article.titre, article.resume) or maroc
    if ville.id != article.ou_id:
        print(f"{article.ou} -> {ville} : {article.titre[:70]}")
        article.ou = ville
        article.save(update_fields=["ou"])
        modifies += 1

print(modifies, "articles modifiés")
