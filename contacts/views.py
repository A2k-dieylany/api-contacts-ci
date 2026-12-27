from django.db.models import Q
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    extend_schema_view,
)
from rest_framework import viewsets
from rest_framework.decorators import action

from config.exceptions import ParametreManquant

from .models import Contact
from .pagination import ContactPagination, ContactPaginationV2
from .serializers import ContactSerializer, ContactSerializerV2, ErreurSerializer

# ---------- Exemples affichés dans Swagger ----------
EXEMPLE_CREATION = OpenApiExample(
    "Nouveau contact client",
    value={
        "nom": "Diop",
        "prenom": "Awa",
        "email": "awa.diop@exemple.sn",
        "telephone": "+221 77 123 45 67",
        "entreprise": "Sénégal Logistique",
        "groupe": "CLIENT",
        "notes": "Rencontrée au salon de Dakar.",
    },
    request_only=True,
)
EXEMPLE_422 = OpenApiExample(
    "Données invalides",
    value={"erreur": {
        "code": "donnees_invalides",
        "message": "Les données envoyées sont invalides.",
        "details": {"email": ["Saisissez une adresse e-mail valide."]},
    }},
    response_only=True,
    status_codes=["422"],
)
EXEMPLE_404 = OpenApiExample(
    "Contact introuvable",
    value={"erreur": {"code": "introuvable",
                      "message": "La ressource demandée est introuvable.", "details": None}},
    response_only=True,
    status_codes=["404"],
)

ERREUR_422 = OpenApiResponse(ErreurSerializer, description="Données invalides", examples=[EXEMPLE_422])
ERREUR_404 = OpenApiResponse(ErreurSerializer, description="Contact introuvable", examples=[EXEMPLE_404])

# Serializer documenté pour chaque version de l'API
SERIALIZERS_PAR_VERSION = {"v1": ContactSerializer, "v2": ContactSerializerV2}


def par_version(fabrique):
    """Crée une documentation par version, chacune limitée à sa version via versions=[...]."""
    return [
        extend_schema(versions=[version], **fabrique(serializer))
        for version, serializer in SERIALIZERS_PAR_VERSION.items()
    ]


@extend_schema_view(
    list=extend_schema(
        summary="Lister les contacts",
        description="Liste paginée. Paramètres : `page` (numéro de page) et `limit` (taille, max 100).",
    ),
    create=par_version(lambda s: dict(
        summary="Créer un contact",
        description="`nom` obligatoire. `email` facultatif mais valide et unique. "
                    "`groupe` : CLIENT, PARTENAIRE, FOURNISSEUR ou AUTRE.",
        examples=[EXEMPLE_CREATION],
        responses={201: s, 422: ERREUR_422},
    )),
    retrieve=par_version(lambda s: dict(
        summary="Récupérer un contact",
        responses={200: s, 404: ERREUR_404},
    )),
    update=par_version(lambda s: dict(
        summary="Modifier un contact",
        examples=[EXEMPLE_CREATION],
        responses={200: s, 404: ERREUR_404, 422: ERREUR_422},
    )),
    destroy=extend_schema(
        summary="Supprimer un contact",
        responses={204: OpenApiResponse(description="Contact supprimé"), 404: ERREUR_404},
    ),
    search=par_version(lambda s: dict(
        summary="Rechercher des contacts",
        description="Recherche partielle, sans tenir compte des majuscules, "
                    "dans le nom, le prénom et l'email, ou par groupe exact.",
        parameters=[
            OpenApiParameter("q", str, required=True, description="Texte recherché (ex. : diop, client)"),
            OpenApiParameter("page", int, description="Numéro de page"),
            OpenApiParameter("limit", int, description="Nombre de résultats par page (max 100)"),
        ],
        responses={200: s(many=True),
                   400: OpenApiResponse(ErreurSerializer, description="Paramètre q manquant")},
    )),
)
@extend_schema(tags=["Contacts"])
class ContactViewSet(viewsets.ModelViewSet):
    """CRUD complet : POST, GET (liste paginée), GET {id}, PUT {id}, DELETE {id}."""

    queryset = Contact.objects.all()
    # Le ticket demande PUT : on n'expose pas PATCH
    http_method_names = ["get", "post", "put", "delete", "head", "options"]

    def get_serializer_class(self):
        """v2 → serializer avec nom_complet ; sinon serializer v1."""
        if getattr(self.request, "version", None) == "v2":
            return ContactSerializerV2
        return ContactSerializer

    @property
    def pagination_class(self):
        """v2 → pagination meta/data ; sinon pagination v1."""
        requete = getattr(self, "request", None)
        if getattr(requete, "version", None) == "v2":
            return ContactPaginationV2
        return ContactPagination

    @action(detail=False, methods=["get"], url_path="search")
    def search(self, request, *args, **kwargs):
        """GET /contacts/search?q=... : recherche par nom, prénom, email ou groupe."""
        q = request.query_params.get("q", "").strip()
        if not q:
            raise ParametreManquant("Le paramètre de recherche « q » est obligatoire.")

        filtre = (
            Q(nom__icontains=q)
            | Q(prenom__icontains=q)
            | Q(email__icontains=q)
            | Q(groupe__iexact=q)
        )
        resultats = self.get_queryset().filter(filtre)

        page = self.paginate_queryset(resultats)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)
