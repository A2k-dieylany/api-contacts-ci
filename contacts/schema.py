"""Documentation OpenAPI (Swagger) de l'API contacts."""

from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    extend_schema_view,
)

from .serializers import SERIALIZERS_PAR_VERSION, ErreurSerializer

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



def par_version(fabrique):
    """Crée une documentation par version, chacune limitée à sa version via versions=[...]."""
    return [
        extend_schema(versions=[version], **fabrique(serializer))
        for version, serializer in SERIALIZERS_PAR_VERSION.items()
    ]


documenter_vue = extend_schema_view(
    list=extend_schema(
        summary="Lister les contacts",
        description="Liste paginée. Paramètres : `page` (numéro de page) et `limit` (taille, max 100).",
    ),
    create=par_version(lambda serializer: dict(
        summary="Créer un contact",
        description="`nom` obligatoire. `email` facultatif mais valide et unique. "
                    "`groupe` : CLIENT, PARTENAIRE, FOURNISSEUR ou AUTRE.",
        examples=[EXEMPLE_CREATION],
        responses={201: serializer, 422: ERREUR_422},
    )),
    retrieve=par_version(lambda serializer: dict(
        summary="Récupérer un contact",
        responses={200: serializer, 404: ERREUR_404},
    )),
    update=par_version(lambda serializer: dict(
        summary="Modifier un contact",
        examples=[EXEMPLE_CREATION],
        responses={200: serializer, 404: ERREUR_404, 422: ERREUR_422},
    )),
    destroy=extend_schema(
        summary="Supprimer un contact",
        responses={204: OpenApiResponse(description="Contact supprimé"), 404: ERREUR_404},
    ),
    search=par_version(lambda serializer: dict(
        summary="Rechercher des contacts",
        description="Recherche partielle, sans tenir compte des majuscules, "
                    "dans le nom, le prénom et l'email, ou par groupe exact.",
        parameters=[
            OpenApiParameter("q", str, required=True, description="Texte recherché (ex. : diop, client)"),
            OpenApiParameter("page", int, description="Numéro de page"),
            OpenApiParameter("limit", int, description="Nombre de résultats par page (max 100)"),
        ],
        responses={200: serializer(many=True),
                   400: OpenApiResponse(ErreurSerializer, description="Paramètre q manquant")},
    )),
)


def documenter_contacts(vue):
    """Applique la documentation Swagger à la vue des contacts."""
    return documenter_vue(extend_schema(tags=["Contacts"])(vue))
