import pytest

from contacts.views import ContactViewSet

pytestmark = pytest.mark.django_db


def test_json_invalide_400(api_client):
    reponse = api_client.post("/api/v1/contacts", data='{"nom": ', content_type="application/json")
    assert reponse.status_code == 400
    assert reponse.data["erreur"]["code"] == "requete_invalide"


def test_uuid_inconnu_404(api_client):
    reponse = api_client.get("/api/v1/contacts/00000000-0000-0000-0000-000000000000")
    assert reponse.status_code == 404
    assert reponse.data["erreur"]["message"] == "La ressource demandée est introuvable."


def test_id_invalide_404(api_client):
    assert api_client.get("/api/v1/contacts/abc").status_code == 404


def test_adresse_inconnue_renvoie_du_json(api_client):
    reponse = api_client.get("/adresse-qui-n-existe-pas")
    assert reponse.status_code == 404
    assert reponse.json()["erreur"]["code"] == "introuvable"


def test_erreur_inattendue_500_sans_fuite(api_client, monkeypatch, caplog):
    def plantage(*args, **kwargs):
        raise RuntimeError("secret interne")

    monkeypatch.setattr(ContactViewSet, "list", plantage)
    reponse = api_client.get("/api/v1/contacts")
    assert reponse.status_code == 500
    assert reponse.data["erreur"]["code"] == "erreur_serveur"
    assert "secret interne" not in str(reponse.data)
    assert "Erreur non gérée" in caplog.text


def test_documentation_swagger_accessible(api_client):
    assert api_client.get("/api/v1/docs").status_code == 200
    assert api_client.get("/api/v1/schema").status_code == 200
