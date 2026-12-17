from django.test import SimpleTestCase

from .detection import DetecteurVille
from .models import Lieu


def lieu(nom, alias=""):
    # Lieu non enregistré en base : suffisant pour tester la détection
    return Lieu(nom_fr=nom, alias=alias, type="ville", latitude=0, longitude=0)


class DetectionVilleTests(SimpleTestCase):
    def setUp(self):
        self.sale = lieu("Salé", "Sala,Sale,Salé,SLA")
        self.fquih = lieu("Fquih Ben Salah")
        self.marrakech = lieu("Marrakesh", "Marrakech,RAK")
        self.safi = lieu("Safi")
        self.d = DetecteurVille([self.sale, self.fquih, self.marrakech, self.safi])

    def test_mot_entier(self):
        # « Sala » ne doit pas être trouvé dans « Salah »
        self.assertEqual(self.d.trouver("Fquih Ben Salah : forum"), self.fquih)
        self.assertIsNone(self.d.trouver("Réunion à Salaheddine"))

    def test_premiere_ville_citee(self):
        self.assertEqual(self.d.trouver("L'ANEF Marrakech-Safi innove"), self.marrakech)
        self.assertEqual(self.d.trouver("De Safi à Marrakech"), self.safi)

    def test_resume_si_titre_vide(self):
        self.assertEqual(self.d.trouver("Le Maroc innove", "réunion à Salé"), self.sale)

    def test_pays_et_capitale(self):
        mauritanie = Lieu(nom_fr="Mauritanie", alias="Nouakchott", type="pays",
                          latitude=0, longitude=0)
        d = DetecteurVille([self.safi, mauritanie])
        self.assertEqual(d.trouver("Nouakchott: réunion avec Safi"), mauritanie)

    def test_codes_majuscules_ignores(self):
        self.assertIsNone(self.d.trouver("Le RAK et la SLA"))
