# Guide de style — API Django REST

## 1. Outils
- `ruff check .` doit passer avant chaque commit (règles E, W, F, I, 120 caractères par ligne).
- `pytest` doit être vert. La CI exige au moins 90 % de couverture.

## 2. Nommage
- `snake_case` pour les fonctions et variables, `PascalCase` pour les classes, `MAJUSCULES` pour les constantes.
- Un nom dit son intention : `terme` plutôt que `q`, `serializer` plutôt que `s`.
- Une valeur métier devient une constante nommée (`LONGUEUR_MIN_NOM`).
- Vocabulaire métier en français, termes techniques Django en anglais.

## 3. Répartition des responsabilités
| Fichier | Rôle |
|---|---|
| `models.py` | Données, propriétés et requêtes métier (QuerySet) |
| `serializers.py` | Validation et représentation |
| `views.py` | Orchestration de la requête, sans logique métier |
| `schema.py` | Documentation OpenAPI |
| `config/exceptions.py` | Format unique des erreurs |

## 4. Fonctions
- Une seule responsabilité, courte, peu d'arguments.
- Aucune logique dupliquée : une règle s'écrit à un seul endroit.

## 5. Tests
- Un bug se corrige en commençant par un test qui échoue.
- Un refactoring ne change pas le comportement : tests verts avant et après.

## 6. Git
- Une branche par sujet, un commit par changement.
- Préfixes `feat:`, `fix:`, `refactor:`, `ci:`, `docs:`.
- Jamais de `.env`, mot de passe ou jeton dans le dépôt.

## 7. Liste de revue
- [ ] Le comportement est correct, y compris avec des entrées invalides.
- [ ] Les accès sont contrôlés (authentification, permissions).
- [ ] Les tests couvrent le changement.
- [ ] Les noms sont compréhensibles sans lire l'implémentation.
- [ ] Pas de duplication ni de code commenté.
- [ ] La documentation est à jour.