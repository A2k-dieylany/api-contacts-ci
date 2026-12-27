def test_health_repond_meme_avec_un_host_inconnu(client):
    reponse = client.get("/health", HTTP_HOST="10.0.0.1")
    assert reponse.status_code == 200
    assert reponse.json() == {"statut": "ok"}
