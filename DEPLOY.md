# Déploiement sur Vercel

## Frontend (Vercel)

1. **Connecter le repo** : [Vercel](https://vercel.com) → Import → `SidewardCobra/webapp`
2. **Root Directory** : définir `frontend` (le frontend Next.js est dans ce dossier)
3. **Variables d'environnement** :
   - `NEXT_PUBLIC_API_URL` = URL de votre backend déployé (ex. `https://votre-backend.railway.app`)

## Backend (à déployer séparément)

Le backend FastAPI **ne peut pas** tourner sur Vercel. Déployez-le sur :
- [Railway](https://railway.app)
- [Render](https://render.com)
- [Fly.io](https://fly.io)

Puis configurez `CORS_ORIGINS` pour autoriser l'URL Vercel (ex. `https://webapp-xxx.vercel.app`).
