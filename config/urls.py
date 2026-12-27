from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path, re_path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def sante(request):
    return JsonResponse({"statut": "ok"})

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health", sante, name="sante"),

    # Documentation : un schéma OpenAPI + un Swagger par version
    path("api/v1/schema", SpectacularAPIView.as_view(
        api_version="v1", custom_settings={"VERSION": "1.0.0"}), name="schema-v1"),
    path("api/v1/docs", SpectacularSwaggerView.as_view(url_name="schema-v1"), name="docs-v1"),
    path("api/v2/schema", SpectacularAPIView.as_view(
        api_version="v2", custom_settings={"VERSION": "2.0.0"}), name="schema-v2"),
    path("api/v2/docs", SpectacularSwaggerView.as_view(url_name="schema-v2"), name="docs-v2"),


    # API versionnée : DRF place « v1 » ou « v2 » dans request.version
    re_path(r"^api/(?P<version>v1|v2)/", include("contacts.urls")),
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
