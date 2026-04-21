# Pipeline DPCR — API Flask

API OCR pour extraction de données depuis permis de conduire et cartes grises (certificats d'immatriculation).

## Endpoints

| Méthode | Route | Description |
|---------|-------|-------------|
| GET | `/health` | Vérification que l'API est en ligne |
| POST | `/extraire` | Détection automatique du type de document |
| POST | `/extraire/permis` | Force le pipeline permis de conduire |
| POST | `/extraire/carte-grise` | Force le pipeline certificat d'immatriculation |

## Format de requête

```
POST /extraire
Content-Type: multipart/form-data

image: <fichier JPEG ou PNG>
```

## Format de réponse (succès)

```json
{
  "type_document": "permis",
  "nom": "RAMADAN ISSA ABDILLAHI",
  "date_naissance": "30/11/2000",
  "succes": true,
  "erreur": null
}
```

## Variables d'environnement requises

Copier `.env.example` → `.env` et remplir :

```
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
SUPABASE_URL=https://xxxxxxxxxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## Déploiement local (Docker)

```bash
# 1. Créer le fichier .env
cp .env.example .env
# Remplir les vraies valeurs dans .env

# 2. Build et run
docker build -t dpcr-api .
docker run -p 5000:5000 --env-file .env dpcr-api

# 3. Tester
curl http://localhost:5000/health
```

## Déploiement sur Render

1. Pousser ce dossier sur GitHub
2. Render → New → Web Service → connecter le repo
3. Render détecte le Dockerfile automatiquement
4. Ajouter les variables d'environnement dans le dashboard
5. Cliquer "Create Web Service"

Le `render.yaml` à la racine configure automatiquement le service.
