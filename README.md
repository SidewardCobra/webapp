# Système de vérification d'empreintes digitales

Vérification d'empreintes réelle par extraction de minuties. **Aucune donnée simulée.** La base est vide au départ ; vous devez enregistrer des images d'empreintes réelles.

## Réutilisation du dépôt GitHub

Le backend intègre le code du dépôt **[Karanraj06/fingerprint-minutiae-extraction](https://github.com/Karanraj06/fingerprint-minutiae-extraction)**. Le pipeline d'extraction a été porté et adapté dans `backend/minutiae/` :

- Normalisation, segmentation, carte d'orientation
- Fréquence des crêtes, filtrage Gabor
- Squelettisation
- Détection des minuties (méthode du crossing number : terminaisons et bifurcations)

Le backend effectue une **extraction réelle des minuties** sur chaque image. Aucune donnée n'est simulée.

## Technologies

- **Backend** : FastAPI, SQLite, extraction de minuties (Karanraj06)
- **Frontend** : Next.js 14 (App Router), TailwindCSS

## Démarrage

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Variables d'environnement optionnelles :
- `CORS_ORIGINS` : origines autorisées, séparées par des virgules (ex. `http://localhost:3000`)
- `MAX_UPLOAD_SIZE` : taille max. des uploads en octets (défaut : 5 Mo)

**API** : http://127.0.0.1:8000  
**Documentation** : http://127.0.0.1:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Puis ouvrez :
- **Enregistrement** : http://localhost:3000/enroll
- **Vérification** : http://localhost:3000/verify

## Structure du projet

```
APPFYC/
├── backend/
│   ├── main.py           # API FastAPI, endpoints
│   ├── matcher.py        # Correspondance des minuties
│   ├── minutiae/         # Code porté depuis Karanraj06
│   │   ├── extractor.py  # extract_minutiae()
│   │   ├── crossing_number.py
│   │   ├── normalization.py
│   │   ├── segmentation.py
│   │   ├── orientation.py
│   │   ├── frequency.py
│   │   ├── gabor_filter.py
│   │   └── skeletonize.py
│   ├── storage/images/
│   ├── storage/templates/
│   └── db.sqlite
├── frontend/
│   ├── app/enroll/page.tsx
│   ├── app/verify/page.tsx
│   └── components/
└── README.md
```

## Endpoints API

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/` | Page d'accueil de l'API |
| POST | `/enroll` | Enregistrer une empreinte (multipart) |
| GET | `/references` | Liste des références |
| GET | `/reference/{id}` | Détails d'une référence |
| POST | `/verify/{id}` | Vérifier une sonde contre une référence |
| GET | `/health` | État du service |

## Données

- **Aucune donnée simulée** : pas d'images d'exemple. Enregistrez vos propres empreintes.
- **Stockage** : images dans `storage/images/`, templates JSON dans `storage/templates/`
- **SQLite** : table `refs(id, label, image_path, template_path, created_at)`

## Images d'empreintes

Utilisez des images d'empreintes réelles (ex. [FVC2002](http://bias.csr.unibo.it/fvc2002/) ou votre propre capteur). Format PNG ou JPG en niveaux de gris recommandé.
