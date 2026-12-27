import pytest

from contacts.models import Contact

URL = "/api/v1/contacts"

pytestmark = pytest.mark.django_db   # tous les tests de ce fichier accèdent à la base


# ---------- Création ----------
def test_creation_reussie(api_client, donnees_contact):
    reponse = api_client.post(URL, donnees_contact, format="json")
    assert reponse.status_code == 201
    assert reponse.data["nom"] == "Sow"
    assert "id" in reponse.data and "created_at" in reponse.data


def test_email_enregistre_en_minuscules(api_client, donnees_contact):
    donnees_contact["email"] = "Fatou.SOW@Exemple.SN"
    reponse = api_client.post(URL, donnees_contact, format="json")
    assert reponse.data["email"] == "fatou.sow@exemple.sn"


def test_nom_obligatoire(api_client, donnees_contact):
    del donnees_contact["nom"]
    reponse = api_client.post(URL, donnees_contact, format="json")
    assert reponse.status_code == 422
    assert "nom" in reponse.data["erreur"]["details"]


def test_nom_trop_court(api_client, donnees_contact):
    donnees_contact["nom"] = "A"
    assert api_client.post(URL, donnees_contact, format="json").status_code == 422


def test_email_invalide(api_client, donnees_contact):
    donnees_contact["email"] = "pas-un-email"
    reponse = api_client.post(URL, donnees_contact, format="json")
    assert reponse.status_code == 422
    assert "email" in reponse.data["erreur"]["details"]


def test_email_en_double_insensible_a_la_casse(api_client, contact, donnees_contact):
    donnees_contact["email"] = "AWA.DIOP@exemple.sn"
    reponse = api_client.post(URL, donnees_contact, format="json")
    assert reponse.status_code == 422
    assert Contact.objects.count() == 1


def test_plusieurs_contacts_sans_email(api_client):
    assert api_client.post(URL, {"nom": "Ba"}, format="json").status_code == 201
    assert api_client.post(URL, {"nom": "Ka"}, format="json").status_code == 201
    assert Contact.objects.filter(email__isnull=True).count() == 2


def test_groupe_invalide(api_client, donnees_contact):
    donnees_contact["groupe"] = "VIP"
    assert api_client.post(URL, donnees_contact, format="json").status_code == 422


def test_telephone_invalide(api_client, donnees_contact):
    donnees_contact["telephone"] = "abc"
    assert api_client.post(URL, donnees_contact, format="json").status_code == 422


# ---------- Lecture ----------
def test_liste_paginee(api_client):
    Contact.objects.bulk_create([Contact(nom=f"Contact {i:02d}") for i in range(15)])
    reponse = api_client.get(URL, {"page": 1, "limit": 10})
    assert reponse.status_code == 200
    assert reponse.data["count"] == 15
    assert len(reponse.data["results"]) == 10
    assert reponse.data["next"] is not None


def test_detail(api_client, contact):
    reponse = api_client.get(f"{URL}/{contact.id}")
    assert reponse.status_code == 200
    assert reponse.data["email"] == "awa.diop@exemple.sn"


# ---------- Modification ----------
def test_modification_put(api_client, contact):
    reponse = api_client.put(f"{URL}/{contact.id}",
                             {"nom": "Diop", "email": "awa.diop@exemple.sn", "groupe": "PARTENAIRE"},
                             format="json")
    assert reponse.status_code == 200
    assert reponse.data["groupe"] == "PARTENAIRE"
    assert reponse.data["updated_at"] != reponse.data["created_at"]


def test_put_avec_email_d_un_autre_contact(api_client, contact):
    autre = Contact.objects.create(nom="Fall", email="fall@exemple.sn")
    reponse = api_client.put(f"{URL}/{autre.id}",
                             {"nom": "Fall", "email": "awa.diop@exemple.sn"}, format="json")
    assert reponse.status_code == 422


def test_patch_non_autorise(api_client, contact):
    assert api_client.patch(f"{URL}/{contact.id}", {"nom": "X"}, format="json").status_code == 405


# ---------- Suppression ----------
def test_suppression(api_client, contact):
    assert api_client.delete(f"{URL}/{contact.id}").status_code == 204
    assert api_client.get(f"{URL}/{contact.id}").status_code == 404


def test_str_du_modele(contact):
    assert str(contact) == "Awa Diop"

def test_email_vide_enregistre_comme_null(api_client):
    reponse = api_client.post(URL, {"nom": "Ndiaye", "email": ""}, format="json")
    assert reponse.status_code == 201
    assert reponse.data["email"] is None
