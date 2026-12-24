# Changelog

Toutes les évolutions notables de l'API Gestionnaire de Contacts sont documentées ici.

Format : [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/).
Versionnage : [SemVer](https://semver.org/lang/fr/) — MAJEUR.MINEUR.CORRECTIF.

## [2.0.0] - 2026-12-24

### Ajouté
- Version **v2** de l'API, accessible sur `/api/v2/`.
- Champ `nom_complet` (lecture seule) dans les réponses : prénom et nom réunis.
- Documentation Swagger dédiée par version : `/api/v1/docs` et `/api/v2/docs`
  (schémas OpenAPI : `/api/v1/schema`, `/api/v2/schema`).

### Modifié — ⚠️ changement cassant (v2 uniquement)
- Nouveau format de pagination pour `GET /contacts` et `GET /contacts/search` :
  - v1 : `{ "count", "next", "previous", "results": [...] }`
  - v2 : `{ "meta": { "total", "page", "pages", "suivant", "precedent" }, "data": [...] }`

### Supprimé
- Les routes sans préfixe de version (`/contacts`, `/docs`, `/schema`)
  sont remplacées par `/api/v1/...` (comportement identique).

### Migrer de la v1 vers la v2
| v1 | v2 |
|---|---|
| `results` | `data` |
| `count` | `meta.total` |
| `next` / `previous` | `meta.suivant` / `meta.precedent` |
| — | `meta.page`, `meta.pages` (nouveaux) |
| `prenom` + `nom` | toujours présents, plus `nom_complet` |

Les validations (nom obligatoire, email valide et unique, format du téléphone)
sont identiques dans les deux versions. **La v1 reste disponible et inchangée.**

## [1.0.0] - 2026-12-22

### Ajouté
- CRUD complet des contacts : créer, lister, consulter, modifier (PUT), supprimer.
- Recherche par nom, prénom, email ou groupe (`/contacts/search?q=`).
- Pagination (`page`, `limit`, max 100).
- Validation des données et erreurs JSON uniformes (400, 404, 422, 500).
- Documentation Swagger (drf-spectacular), tests pytest, pipeline GitLab CI.