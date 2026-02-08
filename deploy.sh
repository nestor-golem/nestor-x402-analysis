#!/bin/bash
# Script de déploiement Nestor Analysis sur Render

set -e

echo "=== Déploiement Nestor Quick Analysis ==="
echo ""

# Vérifier que les fichiers existent
if [ ! -f "main.py" ]; then
    echo "❌ Erreur: main.py non trouvé"
    exit 1
fi

if [ ! -f "requirements.txt" ]; then
    echo "❌ Erreur: requirements.txt non trouvé"
    exit 1
fi

echo "✅ Fichiers présents"
echo ""

# Créer un repo git temporaire si nécessaire
if [ ! -d ".git" ]; then
    echo "📦 Initialisation Git..."
    git init
    git add .
    git commit -m "Initial commit - Nestor Analysis API"
fi

echo ""
echo "=== Instructions pour Render ==="
echo ""
echo "1. Va sur https://render.com et connecte-toi"
echo "2. Dashboard → New → Blueprint"
echo "3. Connecte ton GitHub et sélectionne ce repo"
echo "4. Render détectera render.yaml et configurera tout"
echo ""
echo "OU (manuel):"
echo "1. New Web Service"
echo "2. Build: pip install -r requirements.txt"
echo "3. Start: uvicorn main:app --host 0.0.0.0 --port \$PORT"
echo ""
echo "=== Fichiers prêts ==="
ls -la
