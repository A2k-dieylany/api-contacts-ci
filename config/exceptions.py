"""Gestion centralisée des erreurs : toutes les erreurs de l'API ont le même format JSON."""
import logging

from rest_framework import status
from rest_framework.exceptions import APIException, ParseError, ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)

CODES_PAR_STATUT = {
    400: "requete_invalide",
    401: "non_authentifie",
    403: "acces_refuse",
    404: "introuvable",
    405: "methode_non_autorisee",
    415: "format_non_supporte",
    422: "donnees_invalides",
}


class ParametreManquant(APIException):
    """400 : un paramètre obligatoire de la requête est absent."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Un paramètre obligatoire est manquant."
    default_code = "parametre_manquant"


def _format(code, message, details=None):
    return {"erreur": {"code": code, "message": message, "details": details}}


def gestionnaire_exceptions(exc, context):
    # 1) DRF transforme d'abord les erreurs qu'il connaît en réponse
    reponse = exception_handler(exc, context)

    # 2) Erreur imprévue : on la note dans les logs, sans rien révéler au client
    if reponse is None:
        logger.exception("Erreur non gérée dans %s", context.get("view"))
        return Response(
            _format("erreur_serveur", "Une erreur interne est survenue."),
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    # 3) Données refusées par les règles de validation -> 422
    if isinstance(exc, ValidationError):
        reponse.status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
        reponse.data = _format("donnees_invalides", "Les données envoyées sont invalides.", reponse.data)
        return reponse

    # 4) Toutes les autres erreurs (400, 404, 405...) au même format
    code = CODES_PAR_STATUT.get(reponse.status_code, "erreur")
    donnees = reponse.data
    if reponse.status_code == 404:
        message = "La ressource demandée est introuvable."
    elif isinstance(exc, ParseError):
        message = "Le corps de la requête n'est pas un JSON valide."
    elif isinstance(donnees, dict) and "detail" in donnees:
        message = str(donnees["detail"])
    else:
        message = "La requête est invalide."
    reponse.data = _format(code, message, None)
    return reponse
