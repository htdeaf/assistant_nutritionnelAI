# 🚀 Guide d'Installation et Démarrage - Assistant Nutritionnel IA

## 📋 Prérequis

- Python 3.11+
- Node.js 18+
- Docker et Docker Compose (optionnel)
- Clés API Edamam (EDAMAM_APP_ID et EDAMAM_APP_KEY)

## 🔧 Installation Manuelle

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
pip install -r requirements.txt

# Créer la base de données
python -m app.database.init_db

# Démarrer le serveur
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## 🐳 Installation avec Docker

```bash
# Créer un fichier .env à la racine
echo "SECRET_KEY=your-secret-key-here" > .env
echo "EDAMAM_APP_ID=your-app-id" >> .env
echo "EDAMAM_APP_KEY=your-app-key" >> .env

# Démarrer tous les services
docker-compose up -d

# Voir les logs
docker-compose logs -f
```

## 📝 Configuration

### Variables d'environnement Backend

Créer `backend/.env`:
```
DATABASE_URL=sqlite:///./nutrition.db
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
EDAMAM_APP_ID=your-edamam-app-id
EDAMAM_APP_KEY=your-edamam-app-key
DEBUG=True
```

### Variables d'environnement Frontend

Créer `frontend/.env`:
```
VITE_API_URL=http://localhost:8000
```

## 🧪 Entraînement des Modèles ML

```bash
# Modèle TDEE
cd ml/training_scripts
python train_tdee_model.py

# Modèle Classification Régime
python train_classifier.py
```

## 📚 Documentation API

Une fois le backend démarré, accéder à:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🎯 Utilisation

1. **Inscription/Connexion**: Créer un compte ou se connecter
2. **Profil**: Compléter son profil physique
3. **Analyses Médicales**: Ajouter ses analyses (optionnel)
4. **TDEE**: Calculer ses besoins caloriques
5. **Sélection Régime**: Obtenir une recommandation de régime
6. **Plan Alimentaire**: Générer un plan personnalisé
7. **Liste de Courses**: Générer et exporter la liste
8. **Historique**: Consulter et noter les recettes

## 🔍 Dépannage

### Erreur de connexion frontend/backend
- Vérifier que CORS est configuré dans `backend/app/main.py`
- Vérifier que `VITE_API_URL` est correct dans `frontend/.env`

### Erreur de base de données
- Exécuter `python -m app.database.init_db` pour créer les tables

### Erreur d'authentification
- Vérifier que `SECRET_KEY` est défini dans les variables d'environnement

## 📞 Support

Pour toute question, consulter la documentation dans `/docs`.

