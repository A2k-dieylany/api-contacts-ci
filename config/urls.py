from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("schema", SpectacularAPIView.as_view(), name="schema"),
    path("docs", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
    path("", include("contacts.urls")),
]


# Réponses JSON pour les erreurs hors API (actives quand DEBUG=False)
def erreur_404(request, exception):
    return JsonResponse({"erreur": {"code": "introuvable",
                                    "message": "Cette adresse n'existe pas.", "details": None}}, status=404)


def erreur_500(request):
    return JsonResponse({"erreur": {"code": "erreur_serveur",
                                    "message": "Une erreur interne est survenue.", "details": None}}, status=500)


handler404 = erreur_404
handler500 = erreur_500