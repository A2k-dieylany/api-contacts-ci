from django.db.models import Q
from rest_framework import viewsets
from rest_framework.decorators import action

from config.exceptions import ParametreManquant

from .models import Contact
from .pagination import ContactPagination, ContactPaginationV2
from .schema import documenter_contacts
from .serializers import SERIALIZERS_PAR_VERSION, ContactSerializer

PAGINATIONS_PAR_VERSION = {"v1": ContactPagination, "v2": ContactPaginationV2}


@documenter_contacts
class ContactViewSet(viewsets.ModelViewSet):
    """CRUD complet : POST, GET (liste paginée), GET {id}, PUT {id}, DELETE {id}."""

    queryset = Contact.objects.all()
    # Le ticket demande PUT : on n'expose pas PATCH
    http_method_names = ["get", "post", "put", "delete", "head", "options"]

    @property
    def version_api(self):
        return getattr(getattr(self, "request", None), "version", None)

    def get_serializer_class(self):
        return SERIALIZERS_PAR_VERSION.get(self.version_api, ContactSerializer)

    @property
    def pagination_class(self):
        return PAGINATIONS_PAR_VERSION.get(self.version_api, ContactPagination)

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
