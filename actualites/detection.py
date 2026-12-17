"""Détection de la ville citée dans le texte d'un article."""
import re

from .models import Lieu

# Alias GeoNames trop courants pour être fiables
ALIAS_IGNORES = {"Medina", "Morocco City"}


def noms_utilisables(lieu):
    """Nom + alias d'un lieu, en écartant ceux qui créent des faux positifs."""
    noms = set()
    for nom in [lieu.nom_fr] + lieu.alias.split(","):
        nom = nom.strip()
        if len(nom) < 3 or nom in ALIAS_IGNORES:
            continue
        if nom.isupper():          # codes aéroport : AGA, FEZ, RAK...
            continue
        if nom[0].islower():       # translittérations : safi, stat, rbat...
            continue
        noms.add(nom)
    return noms


class DetecteurVille:
    """Construit une seule regex avec tous les noms de villes.

    - mots entiers : « Sala » ne correspond pas dans « Salah » ;
    - re.search renvoie la correspondance la plus à gauche, donc la
      première ville citée ;
    - les noms sont triés du plus long au plus court : à position égale,
      « Fquih Ben Salah » l'emporte sur un nom plus court.
    """

    def __init__(self, lieux=None):
        if lieux is None:
            # Villes et pays, sauf le Maroc : il est cité dans presque tous
            # les titres et sert de valeur par défaut
            lieux = Lieu.objects.exclude(type="pays", nom_fr="Maroc")
        self.ville_par_nom = {}
        for lieu in lieux:
            for nom in noms_utilisables(lieu):
                self.ville_par_nom.setdefault(nom, lieu)

        noms = sorted(self.ville_par_nom, key=len, reverse=True)
        motif = "|".join(re.escape(n) for n in noms)
        # (?<!\w) et (?!\w) : limites de mot compatibles avec les accents
        self.regex = re.compile(rf"(?<!\w)(?:{motif})(?!\w)")

    def trouver(self, *textes):
        """Renvoie la ville citée en premier, en cherchant d'abord dans le
        titre puis dans le résumé. None si aucune ville n'est trouvée."""
        for texte in textes:
            resultat = self.regex.search(texte or "")
            if resultat:
                return self.ville_par_nom[resultat.group()]
        return None
