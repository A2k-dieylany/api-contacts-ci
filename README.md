# API REST — Gestionnaire de Contacts

API REST pour gérer le carnet d'adresses professionnel d'une PME : les commerciaux peuvent **ajouter, consulter, modifier, rechercher et supprimer** des contacts (clients, partenaires, fournisseurs) depuis n'importe quel outil qui consomme une API REST.

Mini-projet de fin de sprint S2 — parcours Développement Backend (Django REST), Formuloo.

---

## Sommaire

1. [Stack technique](#stack-technique)
2. [Prérequis](#prérequis)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Lancement](#lancement)
6. [Documentation interactive (Swagger)](#documentation-interactive-swagger)
7. [Modèle de données](#modèle-de-données)
8. [Endpoints](#endpoints)
9. [Exemples cURL](#exemples-curl)
10. [Format des erreurs](#format-des-erreurs)
11. [Tests](#tests)
12. [Intégration continue](#intégration-continue)
13. [Structure du projet](#structure-du-projet)

---

## Stack technique

| Élément | Choix |
|---|---|
| Langage | Python 3.12 |
| Framework | Django 5.2 + Django REST Framework |
| Base de données | PostgreSQL 14 |
| ORM et migrations | ORM Django + migrations Django |
| Validation | Serializers DRF |
| Documentation | Swagger UI via drf-spectacular (`/docs`) |
| Configuration | Variables d'environnement (`.env`, `DB_URL`) |
| Tests | pytest, pytest-django, pytest-cov |
| CI | GitLab CI |

> Le ticket mentionnait FastAPI ; l'utilisation de Django REST Framework a été validée par l'encadrante. Équivalences : Pydantic → serializers DRF, SQLAlchemy/Alembic → ORM et migrations Django, Swagger FastAPI → drf-spectacular.

## Prérequis

- Python 3.12
- PostgreSQL 14 ou plus
- Git

## Installation

```bash
# 1. Cloner le dépôt et se placer sur la branche de livraison
git clone https://gitlab.formuloo.com/formuloo-backend/mini-projets/s2-api-contacts.git
cd s2-api-contacts
git checkout dieylany-khouma

# 2. Créer et activer l'environnement virtuel
python3.12 -m venv .venv
source .venv/bin/activate

# 3. Installer les dépendances
pip install -r requirements.txt
```

### Créer la base de données PostgreSQL

```bash
sudo service postgresql start
sudo -u postgres psql
```

```sql
CREATE USER contacts_user WITH PASSWORD 'choisir_un_mot_de_passe' CREATEDB;
CREATE DATABASE contacts_db OWNER contacts_user;
\q
```

> `CREATEDB` permet à pytest de créer la base de test temporaire.

## Configuration

Copier le fichier d'exemple, puis renseigner ses propres valeurs :

```bash
cp .env.example .env
```

| Variable | Rôle | Exemple |
|---|---|---|
| `SECRET_KEY` | Clé secrète Django | générée (voir ci-dessous) |
| `DEBUG` | Mode débogage | `True` en local, `False` en production |
| `ALLOWED_HOSTS` | Domaines autorisés | `localhost,127.0.0.1` |
| `DB_URL` | Connexion à PostgreSQL | `postgres://contacts_user:mot_de_passe@localhost:5432/contacts_db` |

Générer une clé secrète :

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

> ⚠️ Le fichier `.env` contient des secrets : il est listé dans `.gitignore` et ne doit **jamais** être commité.
> Le mot de passe de `DB_URL` ne doit pas contenir de caractères spéciaux (`@`, `:`, `/`, `#`), sinon il faut les encoder.

## Lancement

```bash
python manage.py migrate      # crée la table "contacts"
python manage.py runserver
```

L'API est disponible sur **http://127.0.0.1:8000**.

## Documentation interactive (Swagger)

**http://127.0.0.1:8000/docs**

Chaque endpoint y est décrit avec des exemples de requêtes et de réponses, et peut être testé directement avec **Try it out**. Le schéma OpenAPI brut est disponible sur `/schema`.

## Modèle de données

Table **`contacts`** :

| Champ | Type | Règles |
|---|---|---|
| `id` | UUID | généré automatiquement |
| `nom` | texte (100) | **obligatoire**, au moins 2 caractères |
| `prenom` | texte (100) | facultatif |
| `email` | email | facultatif, **format valide**, **unique** (insensible à la casse, stocké en minuscules) |
| `telephone` | texte (30) | facultatif, chiffres, espaces, `+`, `-`, `()` |
| `entreprise` | texte (150) | facultatif |
| `groupe` | énumération | `CLIENT`, `PARTENAIRE`, `FOURNISSEUR`, `AUTRE` (défaut : `AUTRE`) |
| `notes` | texte libre | facultatif |
| `created_at` | date et heure | automatique à la création |
| `updated_at` | date et heure | automatique à chaque modification |

## Endpoints

| Méthode | URL | Description | Succès |
|---|---|---|---|
| `POST` | `/contacts` | Créer un contact | 201 |
| `GET` | `/contacts?page=1&limit=10` | Lister les contacts (paginé) | 200 |
| `GET` | `/contacts/{id}` | Récupérer un contact | 200 |
| `PUT` | `/contacts/{id}` | Modifier un contact | 200 |
| `DELETE` | `/contacts/{id}` | Supprimer un contact | 204 |
| `GET` | `/contacts/search?q=...` | Rechercher par nom, prénom, email ou groupe | 200 |

**Pagination** : `page` (numéro de page, défaut 1) et `limit` (taille de page, défaut 10, maximum 100). La réponse contient `count`, `next`, `previous` et `results`.

## Exemples cURL

> Remplacer `ID` par l'UUID renvoyé lors de la création.

### Créer un contact — `201`

```bash
curl -X POST http://127.0.0.1:8000/contacts \
  -H "Content-Type: application/json" \
  -d '{"nom": "Diop", "prenom": "Awa", "email": "awa.diop@exemple.sn", "telephone": "+221 77 123 45 67", "entreprise": "Sénégal Logistique", "groupe": "CLIENT"}'
```

```json
{
  "id": "1d353511-2448-42d9-bb0b-390ae5597c44",
  "nom": "Diop",
  "prenom": "Awa",
  "email": "awa.diop@exemple.sn",
  "telephone": "+221 77 123 45 67",
  "entreprise": "Sénégal Logistique",
  "groupe": "CLIENT",
  "notes": "",
  "created_at": "2026-12-20T23:36:41.842695Z",
  "updated_at": "2026-12-20T23:36:41.842724Z"
}
```

### Lister les contacts (paginé) — `200`

```bash
curl "http://127.0.0.1:8000/contacts?page=1&limit=10"
```

```json
{
  "count": 25,
  "next": "http://127.0.0.1:8000/contacts?limit=10&page=2",
  "previous": null,
  "results": [ { "id": "…", "nom": "Diop", "…": "…" } ]
}
```

### Récupérer un contact — `200`

```bash
curl http://127.0.0.1:8000/contacts/ID
```

### Modifier un contact — `200`

```bash
curl -X PUT http://127.0.0.1:8000/contacts/ID \
  -H "Content-Type: application/json" \
  -d '{"nom": "Diop", "prenom": "Awa", "email": "awa.diop@exemple.sn", "groupe": "PARTENAIRE"}'
```

> `PUT` remplace le contact : les champs obligatoires (`nom`) doivent être envoyés.

### Supprimer un contact — `204`

```bash
curl -X DELETE http://127.0.0.1:8000/contacts/ID
```

### Rechercher — `200`

```bash
# par nom (recherche partielle, sans tenir compte des majuscules)
curl "http://127.0.0.1:8000/contacts/search?q=diop"

# par email
curl "http://127.0.0.1:8000/contacts/search?q=exemple.sn"

# par groupe
curl "http://127.0.0.1:8000/contacts/search?q=client&page=1&limit=5"
```

## Format des erreurs

Toutes les erreurs ont le **même format JSON** :

```json
{
  "erreur": {
    "code": "donnees_invalides",
    "message": "Les données envoyées sont invalides.",
    "details": { "email": ["Saisissez une adresse e-mail valide."] }
  }
}
```

| Statut | `code` | Quand |
|---|---|---|
| 400 | `requete_invalide` | JSON mal formé, paramètre `q` manquant |
| 404 | `introuvable` | contact ou adresse inexistants |
| 405 | `methode_non_autorisee` | méthode non prévue (ex. `PATCH`, `DELETE /contacts`) |
| 422 | `donnees_invalides` | données refusées par la validation (détail par champ dans `details`) |
| 500 | `erreur_serveur` | erreur interne — message neutre, détail uniquement dans les logs |

### Tests manuels des erreurs

```bash
# 422 — plusieurs erreurs de validation
curl -X POST http://127.0.0.1:8000/contacts -H "Content-Type: application/json" \
  -d '{"nom": "A", "email": "pas-un-email", "groupe": "VIP"}'

# 422 — email déjà utilisé (insensible à la casse)
curl -X POST http://127.0.0.1:8000/contacts -H "Content-Type: application/json" \
  -d '{"nom": "Fall", "email": "AWA.DIOP@exemple.sn"}'

# 400 — JSON mal formé
curl -X POST http://127.0.0.1:8000/contacts -H "Content-Type: application/json" -d '{"nom": '

# 400 — recherche sans q
curl http://127.0.0.1:8000/contacts/search

# 404 — contact inexistant
curl http://127.0.0.1:8000/contacts/00000000-0000-0000-0000-000000000000

# 405 — méthode non autorisée
curl -X DELETE http://127.0.0.1:8000/contacts
```

## Tests

**29 tests automatisés** (pytest-django) : CRUD, validation, pagination, recherche, format des erreurs (400, 404, 405, 422, 500) et documentation.

```bash
pytest                                       # lancer les tests
pytest --cov --cov-report=term-missing       # avec la couverture
pytest --cov --cov-report=html               # rapport détaillé dans htmlcov/
```

Couverture actuelle : **99 %**.

## Intégration continue

Le fichier `.gitlab-ci.yml` lance, à chaque push, un PostgreSQL 14 temporaire puis les tests avec la couverture. Le pipeline échoue si la couverture descend sous **90 %** (`--cov-fail-under=90`). Les rapports de tests (JUnit) et de couverture (Cobertura) s'affichent dans GitLab.

## Structure du projet

```
.
├── config/
│   ├── settings.py        # configuration (lue depuis .env)
│   ├── urls.py            # routes, /docs, gestionnaires 404/500 JSON
│   └── exceptions.py      # gestion centralisée des erreurs
├── contacts/
│   ├── models.py          # modèle Contact (table "contacts")
│   ├── serializers.py     # validation des données
│   ├── views.py           # endpoints CRUD + recherche
│   ├── pagination.py      # pagination page / limit
│   ├── urls.py            # routeur /contacts
│   └── migrations/
├── tests/                 # 29 tests pytest
├── .env.example           # modèle de configuration
├── .gitlab-ci.yml         # pipeline CI
├── pytest.ini
├── .coveragerc
└── requirements.txt
```

## Convention Git

- Branche de livraison : `dieylany-khouma` (créée depuis `develop`)
- Une sous-branche par fonctionnalité, fusionnée par merge request vers `dieylany-khouma`
- Commits conventionnels : `feat`, `fix`, `test`, `docs`, `ci`, `chore`

---

**Auteur** : Dieylany Khouma — stagiaire Développeur Backend, Formuloo