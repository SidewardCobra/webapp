# Audit complet de l'application — Vérification d'empreintes

**Date** : 3 février 2026  
**Projet** : APPFYC — Système de vérification d'empreintes digitales

---

## 1. Vue d'ensemble

| Composant | Technologie | État |
|-----------|-------------|------|
| Backend | FastAPI, SQLite, OpenCV | ✅ Fonctionnel |
| Frontend | Next.js 14, React, TailwindCSS | ✅ Fonctionnel |
| Extraction | Pipeline Karanraj06 (minuties) | ✅ Intégré |
| Matching | Nearest-neighbor + tolérance angle | ✅ Implémenté |

---

## 2. Structure du projet

### 2.1 Cohérence
- **Backend** : `main.py` bien structuré, modules `minutiae/` et `formal_language/` séparés.
- **Code mort** : Le dossier `src/` (Gradio) et `app.py` coexistent avec le backend FastAPI — confusion possible.
- **formal_language** : Module utilisé par le backend pour `/verify` mais le frontend n'affiche plus ces données (design simplifié).

### 2.2 Recommandations
- Documenter clairement : `app.py` = démo Gradio pédagogique, `backend/` = API production.
- Optionnel : retirer le calcul `formal_language`/DFA du endpoint verify si jamais réutilisé par le frontend.

---

## 3. Sécurité

### 3.1 Points positifs ✅
- Requêtes SQL paramétrées (pas d’injection SQL).
- Validation `content_type` sur les uploads.
- Chemins de fichiers contrôlés (pas de path traversal direct).

### 3.2 Points d'attention ⚠️
- **CORS** : Origines multiples (`localhost:3000`, `3001`, `3002`) — en production restreindre aux domaines autorisés.
- **Upload** : Pas de limite stricte de taille (DoS possible).
- **Authentification** : Aucune — API ouverte à tous.
- **ref_id** : Vérifié via la base (404 si absent) — correct.

### 3.3 Recommandations
- Ajouter `File(max_size=5_000_000)` ou équivalent (ex. 5 Mo).
- En production : auth (JWT, API key) et CORS limité.

---

## 4. Backend

### 4.1 Endpoints
| Endpoint | Méthode | Statut |
|----------|---------|--------|
| `/` | GET | ✅ |
| `/enroll` | POST | ✅ |
| `/references` | GET | ✅ |
| `/reference/{id}` | GET | ✅ |
| `/verify/{id}` | POST | ✅ |
| `/health` | GET | ✅ |

### 4.2 Gestion des erreurs
- `HTTPException` utilisée correctement.
- Nettoyage des fichiers temporaires (`probe_path.unlink`) en `finally`.
- Rollback partiel : suppression de l’image si l’extraction échoue.

### 4.3 Performance
- **formal_language + DFA** : Calculés à chaque `/verify` sans être affichés — surcharge inutile.
- **SQLite** : Connexion ouverte/fermée par requête — adapté pour un usage léger.
- **Graphviz** : Utilisé pour le diagramme DFA — peut être lent ou indisponible selon l’environnement.

### 4.4 Code
- `get_db()` : pas de contexte `with` — risque de fuites si une exception survient avant `conn.close()`. Recommandation : `with get_db() as conn:` ou `try/finally`.

---

## 5. Frontend

### 5.1 Pages
| Route | Fichier | Statut |
|-------|---------|--------|
| `/` | `app/page.tsx` | ✅ |
| `/enroll` | `app/enroll/page.tsx` | ✅ |
| `/verify` | `app/verify/page.tsx` | ✅ |
| 404 | `app/not-found.tsx` | ✅ |

### 5.2 Fuite mémoire
- `URL.createObjectURL()` utilisé sans `URL.revokeObjectURL()` :
  - `verify/page.tsx` (ligne 126) : preview sonde.
  - `UploadCard.tsx` (ligne 18) : preview fichier.
- Risque : accumulation de blobs en mémoire lors de changements de fichier.

### 5.3 API client (`lib/api.ts`)
- `API_BASE` : fallback `http://127.0.0.1:8000` — correct.
- Gestion d’erreurs : récupération de `detail` depuis la réponse JSON.
- Pas de timeout sur les `fetch` — requêtes longues (extraction) peuvent rester en attente indéfiniment.

### 5.4 Composants
- `UploadCard` : drag & drop, preview, validation `image/*`.
- `ReferencePicker` : affichage des références, état de chargement.
- `ThresholdSlider` : seuil 0–1.
- `ResultsPanel` : score, paires, décision.

### 5.5 Middleware
- Redirection des routes invalides vers `/` — évite les 404 sur URL inconnues.
- `matcher` : exclut `_next`, `api`, `favicon.ico`, fichiers statiques.

---

## 6. Dépendances

### 6.1 Backend
```
fastapi, uvicorn, python-multipart, numpy, opencv-python,
scikit-image, scipy, PyWavelets, graphviz
```
- Versions non épinglées (`>=`) — risque de régression lors des mises à jour.

### 6.2 Frontend
```
next 14.2.0, react ^18.2.0
```
- Next.js 14.2.0 — version antérieure à la dernière LTS.

### 6.3 Recommandations
- Ajouter `package-lock.json` / `pip freeze` ou `requirements.txt` avec versions exactes pour la prod.
- Prévoir une mise à jour de Next.js (compatibilité et correctifs).

---

## 7. Accessibilité et UX

- Labels explicites sur les champs.
- Messages d’erreur en français.
- Indicateurs de chargement (enroll, verify).
- `alt` sur les images, mais quelques textes génériques ("Reference", "Probe").

---

## 8. Tests

- Aucun test unitaire ou d’intégration détecté.
- Recommandation : ajouter des tests pour `matcher.py`, `formal_language/symbolization.py`, `formal_language/dfa.py`, et des tests E2E pour les parcours critiques.

---

## 9. Documentation

- `README.md` : structure, démarrage, endpoints — correct.
- Pas de doc OpenAPI détaillée (modèles de requête/réponse).
- Swagger UI disponible via FastAPI (`/docs`).

---

## 10. Synthèse des actions recommandées

### Priorité haute — ✅ Corrigées (fév. 2026)
1. ~~Corriger la fuite mémoire~~ : `revokeObjectURL` ajouté dans `verify/page.tsx` et `UploadCard.tsx`.
2. ~~Limiter la taille des uploads~~ : `MAX_UPLOAD_SIZE` (5 Mo par défaut).
3. ~~Gérer les connexions SQLite~~ : `get_db()` converti en context manager `with`.

### Priorité moyenne — ✅ Corrigées
4. ~~Restreindre les origines CORS~~ : variable `CORS_ORIGINS` configurable.
5. Épingler les versions des dépendances.
6. Supprimer ou documenter le calcul `formal_language` dans `/verify` s’il n’est pas utilisé.

### Priorité basse
7. Ajouter des tests (unitaires, API).
8. Documenter la configuration et les variables d’environnement.
9. Mettre à jour Next.js.

---

## Annexe : Fichiers analysés

```
backend/main.py, matcher.py, minutiae/*, formal_language/*
frontend/app/*, components/*, lib/api.ts, middleware.ts
README.md, .gitignore, package.json, requirements.txt
```
