from rest_framework.pagination import PageNumberPagination


class ContactPagination(PageNumberPagination):
    """Pagination ?page=2&limit=10, comme demandé par le ticket."""
    page_size = 10                    # valeur par défaut si limit n'est pas précisé
    page_query_param = "page"
    page_size_query_param = "limit"
    max_page_size = 100               # limite haute, pour éviter ?limit=1000000
    page_query_description = "Numéro de la page."
    page_size_query_description = "Nombre de résultats par page (max 100)."