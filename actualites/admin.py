from django.contrib import admin

# Register your models here.
from .models import Lieu, Article
admin.site.register(Lieu)
admin.site.register(Article)