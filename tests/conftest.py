import pytest
from rest_framework.test import APIClient

from contacts.models import Contact


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def contact(db):
    """Un contact déjà présent en base."""
    return Contact.objects.create(
        nom="Diop", prenom="Awa", email="awa.diop@exemple.sn",
        entreprise="Sénégal Logistique", groupe=Contact.Groupe.CLIENT,
    )


@pytest.fixture
def donnees_contact():
    """Données valides pour créer un contact."""
    return {"nom": "Sow", "prenom": "Fatou", "email": "fatou.sow@exemple.sn",
            "telephone": "+221 77 123 45 67", "groupe": "FOURNISSEUR"}
