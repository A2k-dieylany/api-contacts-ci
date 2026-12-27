"""Contrôle de santé pour le load balancer."""

from django.http import JsonResponse


class SanteMiddleware:
    """Répond à /health avant la vérification de ALLOWED_HOSTS."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == "/health":
            return JsonResponse({"statut": "ok"})
        return self.get_response(request)
