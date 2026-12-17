from django.db.models import Count, Max
from django.http import JsonResponse
from django.shortcuts import render
from .models import Lieu, Article


def lieux_api(request):
    lieux = (
        Lieu.objects
        .annotate(nb=Count("article"))
        .filter(nb__gt=0)
        .values("id", "nom_fr", "type", "latitude", "longitude", "nb")
    )
    return JsonResponse(list(lieux), safe=False)

def articles_lieu_api(request, lieu_id):
    articles = (
        Article.objects
        .filter(ou_id=lieu_id)
        .order_by("-date_publication")
        .values("titre", "lien", "date_publication")
    )
    return JsonResponse(list(articles), safe=False)

def carte(request):
    # Infos affichées dans la légende : nombre d'articles et date du plus récent
    contexte = {
        "nb_articles": Article.objects.count(),
        "derniere_maj": Article.objects.aggregate(d=Max("date_publication"))["d"],
    }
    return render(request, "carte.html", contexte)

