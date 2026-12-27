import pytest

from contacts.models import Contact

URL = "/api/v1/contacts/search"
pytestmark = pytest.mark.django_db


@pytest.fixture
def carnet(db):
    Contact.objects.create(nom="Diop", prenom="Awa", email="awa@exemple.sn", groupe="CLIENT")
    Contact.objects.create(nom="Sow", prenom="Fatou", email="fatou@fournitures.sn", groupe="FOURNISSEUR")
    Contact.objects.create(nom="Diallo", prenom="Ibrahima", groupe="CLIENT")


def noms(reponse):
    return sorted(c["nom"] for c in reponse.data["results"])


def test_recherche_par_nom_partielle(api_client, carnet):
    assert noms(api_client.get(URL, {"q": "dio"})) == ["Diop"]


def test_recherche_par_email(api_client, carnet):
    assert noms(api_client.get(URL, {"q": "fournitures"})) == ["Sow"]


def test_recherche_par_groupe(api_client, carnet):
    assert noms(api_client.get(URL, {"q": "client"})) == ["Diallo", "Diop"]


def test_recherche_paginee(api_client, carnet):
    reponse = api_client.get(URL, {"q": "client", "limit": 1})
    assert reponse.data["count"] == 2 and len(reponse.data["results"]) == 1


def test_recherche_sans_resultat(api_client, carnet):
    assert api_client.get(URL, {"q": "zzz"}).data["count"] == 0


def test_recherche_sans_q(api_client):
    reponse = api_client.get(URL)
    assert reponse.status_code == 400
    assert reponse.data["erreur"]["code"] == "requete_invalide"
