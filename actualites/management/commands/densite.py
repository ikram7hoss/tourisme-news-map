"""Calcule une carte de densité des articles (KDE) et l'enregistre en
GeoTIFF (pour QGIS) et en PNG (pour la carte Leaflet).

    python manage.py densite
"""
from pathlib import Path

import numpy as np
import rasterio
from matplotlib import colormaps
from matplotlib.image import imsave
from rasterio.transform import from_bounds
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db.models import Count

from actualites.models import Lieu

# Emprise du Maroc (ouest, sud, est, nord) en degrés.
# ATTENTION : la même emprise est écrite dans carte.html (L.imageOverlay).
EMPRISE = (-17.5, 20.7, -0.9, 36.0)
PIXEL_M = 5000          # taille visée d'un pixel : 5 km
RAYON_KM = 30           # rayon de lissage (écart-type de la gaussienne)
DOSSIER = Path(settings.BASE_DIR) / "actualites" / "static" / "densite"

R_TERRE = 6378137.0     # rayon utilisé par Web Mercator, en mètres


def vers_mercator(lon, lat):
    """Degrés -> mètres Web Mercator (EPSG:3857), la projection de Leaflet."""
    x = R_TERRE * np.radians(lon)
    y = R_TERRE * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))
    return x, y


def vers_degres(x, y):
    """Mètres Web Mercator -> degrés."""
    lon = np.degrees(x / R_TERRE)
    lat = np.degrees(2 * np.arctan(np.exp(y / R_TERRE)) - np.pi / 2)
    return lon, lat


class Command(BaseCommand):
    help = "Calcule la densité des articles (GeoTIFF + PNG)"

    def handle(self, *args, **options):
        # 1. Villes et nombre d'articles (le point « Maroc » est exclu :
        #    ce n'est pas un vrai lieu)
        lieux = list(
            Lieu.objects.filter(type="ville")
            .annotate(nb=Count("article")).filter(nb__gt=0)
            .values_list("longitude", "latitude", "nb")
        )
        if not lieux:
            self.stdout.write("Aucun article localisé : rien à calculer")
            return
        lon_v, lat_v, poids = (np.array(c, dtype=float) for c in zip(*lieux))

        # 2. Grille régulière en Web Mercator, couvrant l'emprise
        xmin, ymin = vers_mercator(EMPRISE[0], EMPRISE[1])
        xmax, ymax = vers_mercator(EMPRISE[2], EMPRISE[3])
        largeur = round((xmax - xmin) / PIXEL_M)
        hauteur = round((ymax - ymin) / PIXEL_M)
        # Centre de chaque pixel ; la ligne 0 est au nord (convention raster)
        xs = xmin + (np.arange(largeur) + 0.5) * (xmax - xmin) / largeur
        ys = ymax - (np.arange(hauteur) + 0.5) * (ymax - ymin) / hauteur
        lon_g, lat_g = vers_degres(*np.meshgrid(xs, ys))

        # 3. KDE : chaque ville dépose une cloche gaussienne pondérée par
        #    son nombre d'articles ; la densité est la somme des cloches.
        densite = np.zeros_like(lon_g)
        for lon, lat, nb in zip(lon_v, lat_v, poids):
            # Distance en km (approximation plane, suffisante à 100 km près)
            dx = (lon_g - lon) * 111.32 * np.cos(np.radians(lat))
            dy = (lat_g - lat) * 111.32
            densite += nb * np.exp(-(dx**2 + dy**2) / (2 * RAYON_KM**2))
        # Divisé par l'aire de la gaussienne -> articles par km²
        densite /= 2 * np.pi * RAYON_KM**2

        DOSSIER.mkdir(parents=True, exist_ok=True)

        # 4. GeoTIFF : les valeurs brutes + le géoréférencement
        with rasterio.open(
            DOSSIER / "densite.tif", "w", driver="GTiff",
            width=largeur, height=hauteur, count=1, dtype="float32",
            crs="EPSG:3857",
            transform=from_bounds(xmin, ymin, xmax, ymax, largeur, hauteur),
        ) as fichier:
            fichier.write(densite.astype("float32"), 1)

        # 5. PNG : valeurs ramenées entre 0 et 1 (racine carrée pour que les
        #    petites villes restent visibles), couleurs jaune -> rouge,
        #    et transparence là où la densité est faible
        norme = np.sqrt(densite / densite.max())
        image = colormaps["YlOrRd"](norme)        # tableau RGBA
        image[..., 3] = np.clip(norme * 3, 0, 0.8)  # opacité max 80 %
        imsave(DOSSIER / "densite.png", image)

        self.stdout.write(self.style.SUCCESS(
            f"Densité calculée sur {len(lieux)} villes ({largeur}x{hauteur} px) "
            f"-> {DOSSIER}"
        ))
