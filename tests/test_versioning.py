"""Tests du versioning : la v1 reste inchangée, la v2 apporte nom_complet et meta/data."""
import json

import pytest

pytestmark = pytest.mark.django_db


def test_v1_format_inchange(api_client, contact):
    """Non-régression : la v1 garde son format d'origine."""
    r = api_client.get("/api/v1/contacts")
    assert r.status_code == 200
    assert {"count", "next", "previous", "results"} <= set(r.data)
    assert "nom_complet" not in r.data["results"][0]


def test_v2_format_meta_data(api_client, contact):
    r = api_client.get("/api/v2/contacts")
    assert r.status_code == 200
    assert set(r.data) == {"meta", "data"}
    assert r.data["meta"]["total"] == 1
    assert r.data["meta"]["page"] == 1
    assert r.data["data"][0]["nom_complet"] == f"{contact.prenom} {contact.nom}".strip()


def test_v2_detail_contient_nom_complet(api_client, contact):
    r = api_client.get(f"/api/v2/contacts/{contact.id}")
    assert r.status_code == 200
    assert "nom_complet" in r.data


def test_v2_recherche_format_meta(api_client, contact):
    r = api_client.get("/api/v2/contacts/search", {"q": contact.nom})
    assert r.status_code == 200
    assert r.data["meta"]["total"] >= 1


def test_v2_creation_valide_comme_v1(api_client, donnees_contact):
    """Les validations sont héritées : une création valide en v1 l'est aussi en v2."""
    r = api_client.post("/api/v2/contacts", donnees_contact, format="json")
    assert r.status_code == 201
    assert "nom_complet" in r.data


def test_version_inconnue_renvoie_404(api_client):
    assert api_client.get("/api/v3/contacts").status_code == 404


@pytest.mark.parametrize("version", ["v1", "v2"])
def test_schema_et_docs_par_version(api_client, version):
    assert api_client.get(f"/api/{version}/schema").status_code == 200
    assert api_client.get(f"/api/{version}/docs").status_code == 200


def test_schema_v2_documente_nom_complet_en_reponse_201(api_client):
    """La doc v2 doit annoncer nom_complet dans la réponse de création."""
    r = api_client.get("/api/v2/schema", {"format": "json"})
    schema = json.loads(r.content)
    post_201 = schema["paths"]["/api/v2/contacts"]["post"]["responses"]["201"]
    ref = post_201["content"]["application/json"]["schema"]["$ref"]
    assert ref.endswith("/ContactSerializerV2")
    assert "nom_complet" in schema["components"]["schemas"]["ContactSerializerV2"]["properties"]
