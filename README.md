# Nestor Quick Analysis - Déploiement Render

## Structure
- `main.py` - Point d'entrée API
- `requirements.txt` - Dépendances
- `render.yaml` - Config Render

## Déploiement

### 1. Créer compte Render (gratuit)
- https://render.com
- Connecter GitHub ou utiliser deploy direct

### 2. Deploy
Option A: BluePrint
- Upload ce dossier sur GitHub
- Connecter repo à Render
- Auto-deploy

Option B: Manual
- New Web Service
- Runtime: Python 3
- Build: `pip install -r requirements.txt`
- Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### 3. Variables d'environnement
```
NESTOR_API_KEY=<générer_une_clé_aléatoire>
```

### 4. URL obtenue
Ex: `https://nestor-analysis.onrender.com`
→ Mettre à jour dans `endpoint_config.json`
