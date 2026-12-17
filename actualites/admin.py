from django.contrib import admin
from .models import Lieu, Article


class LieuAdmin(admin.ModelAdmin):
    search_fields = ["nom_fr"]
    list_display = ["nom_fr", "type", "latitude", "longitude"]


admin.site.register(Lieu, LieuAdmin)
admin.site.register(Article)