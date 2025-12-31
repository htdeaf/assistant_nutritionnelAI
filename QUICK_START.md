# 🚀 Démarrage Rapide - Assistant Nutritionnel IA

## ⚡ Démarrage en 3 étapes

### 1️⃣ Configuration des Variables d'Environnement

**Backend** (`backend/.env`):
```env
DATABASE_URL=sqlite:///./nutrition.db
SECRET_KEY=changez-moi-en-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
EDAMAM_APP_ID=votre-app-id
EDAMAM_APP_KEY=votre-app-key
DEBUG=True
```

**Frontend** (`frontend/.env`):
```env
VITE_API_URL=http://localhost:8000
```

### 2️⃣ Installation des Dépendances

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

### 3️⃣ Initialisation et Démarrage

**Backend:**
```bash
# Créer la base de données
python -m app.database.init_db

# Démarrer le serveur
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
npm run dev
```

## 🌐 Accès

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **Documentation API**: http://localhost:8000/docs

## 🐳 Alternative Docker

```bash
# Créer .env à la racine
echo "SECRET_KEY=your-secret-key" > .env
echo "EDAMAM_APP_ID=your-id" >> .env
echo "EDAMAM_APP_KEY=your-key" >> .env

# Démarrer
docker-compose up -d

# Voir les logs
docker-compose logs -f
```

## 📚 Workflow Utilisateur

1. **Inscription** → Créer un compte
2. **Profil** → Compléter profil physique
3. **Analyses** → Ajouter analyses médicales (optionnel)
4. **TDEE** → Calculer besoins caloriques
5. **Régime** → Obtenir recommandation de régime
6. **Plan** → Générer plan alimentaire personnalisé
7. **Courses** → Générer liste de courses
8. **Historique** → Noter et consulter les recettes

## ✅ Vérification

Testez l'API:
```bash
curl http://localhost:8000/
```

Vous devriez voir:
```json
{"message": "Bienvenue dans l'API de l'Assistant Nutritionnel..."}
```

## 🔧 Dépannage

**Erreur CORS?**
→ Vérifier que `backend/app/main.py` a CORS configuré

**Erreur DB?**
→ Exécuter `python -m app.database.init_db`

**Erreur import?**
→ Vérifier que toutes les dépendances sont installées

**Frontend ne se connecte pas?**
→ Vérifier `VITE_API_URL` dans `frontend/.env`

