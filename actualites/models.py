from django.db import models

class Lieu(models.Model):
    TYPE_CHOICES = [
            ("ville", "Ville"),
            ("pays", "Pays"),
        ]
    nom_fr = models.CharField(max_length=100)
    type = models.CharField(max_length=5,choices=TYPE_CHOICES)
    nom_ar = models.CharField(max_length=100,blank=True)
    alias = models.TextField(blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    def __str__(self):
        return self.nom_fr
    
class Article(models.Model):
    titre = models.CharField(max_length=500)
    lien = models.URLField(max_length=500, unique=True)
    ou = models.ForeignKey(Lieu, on_delete=models.CASCADE)
    resume = models.TextField(blank=True)
    date_publication = models.DateTimeField()
    langue = models.CharField(max_length=2, choices=[('fr', 'Français'), ('ar', 'Arabe')], default ='fr' )
    # Rubrique du flux RSS d'origine (regional, economie, culture, monde)
    categorie = models.CharField(max_length=20, blank=True)
    def __str__(self):
        return self.titre

