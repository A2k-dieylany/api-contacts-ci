from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class ContactPagination(PageNumberPagination):
    """Pagination ?page=2&limit=10, comme demandé par le ticket."""
    page_size = 10                    # valeur par défaut si limit n'est pas précisé
    page_query_param = "page"
    page_size_query_param = "limit"
    max_page_size = 100               # limite haute, pour éviter ?limit=1000000
    page_query_description = "Numéro de la page."
    page_size_query_description = "Nombre de résultats par page (max 100)."

class ContactPaginationV2(ContactPagination):
    """v2 : métadonnées regroupées dans « meta », résultats dans « data »."""

    def get_paginated_response(self, data):
        return Response({
            "meta": {
                "total": self.page.paginator.count,
                "page": self.page.number,
                "pages": self.page.paginator.num_pages,
                "suivant": self.get_next_link(),
                "precedent": self.get_previous_link(),
            },
            "data": data,
        })

    def get_paginated_response_schema(self, schema):
        """Décrit ce format à Swagger (sinon la doc v2 montrerait le format v1)."""
        return {
            "type": "object",
            "required": ["meta", "data"],
            "properties": {
                "meta": {
                    "type": "object",
                    "properties": {
                        "total": {"type": "integer", "example": 42},
                        "page": {"type": "integer", "example": 1},
                        "pages": {"type": "integer", "example": 5},
                        "suivant": {"type": "string", "format": "uri", "nullable": True},
                        "precedent": {"type": "string", "format": "uri", "nullable": True},
                    },
                },
                "data": schema,
            },
        }
