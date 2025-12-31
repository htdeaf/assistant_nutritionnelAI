# 🥗 Assistant Nutritionnel IA Personnalisé (Version Edamam)

Système complet d'assistance nutritionnelle basé sur l'intelligence artificielle, utilisant l'API Edamam pour la gestion des recettes et des données nutritionnelles.

## 📋 Vue d'ensemble

L'Assistant Nutritionnel IA est une application web complète qui combine :
- **Application Web** (Frontend React + Backend FastAPI)
- **Base de données PostgreSQL** (recettes, utilisateurs, analyses)
- **Pipeline IA** (Machine Learning pour TDEE, classification de régime, recommandations)
- **Pipeline MLOps/DataOps** (Airflow/Astro pour import automatisé des recettes Edamam)

## 🏗️ Architecture

Le système est composé de quatre blocs majeurs qui communiquent pour produire un plan alimentaire intelligent et personnalisé :

1. **Application Web** : Interface utilisateur avec graphiques et plans alimentaires
2. **Base de données** : Stockage des recettes Edamam, utilisateurs, analyses et plans
3. **Pipeline IA** : Modèles ML pour TDEE, classification et recommandation
4. **Pipeline MLOps** : Orchestration automatisée avec Airflow/Astro

## 🚀 Fonctionnalités principales

### Pages de l'application

- 🏠 **Page d'accueil** : Présentation et authentification
- 👤 **Inscription/Connexion** : Gestion des utilisateurs avec JWT
- 🧬 **Profil utilisateur** : Données personnelles (âge, sexe, poids, taille, activité, objectif, allergies, contraintes)
- 🧪 **Analyses médicales** : Glycémie, cholestérol, vitamine D, tension, triglycérides
- 📊 **Estimation TDEE** : Calcul des calories nécessaires via modèle XGBoost
- 🍽️ **Sélection du régime** : Classification IA (low-carb, mediterranean, high-protein, keto, vegan, diabetic-friendly)
- 🥗 **Génération du plan alimentaire** : Système hybride (Content-Based + Collaborative Filtering)
- 🛒 **Liste de courses** : Agrégation et export (PDF, Excel, JSON)
- 📂 **Feedback/Historique** : Amélioration continue des recommandations

### Pipeline IA

- **Modèle TDEE** : Prédiction des calories nécessaires (XGBoost)
- **Classification de régime** : Sélection du type de régime optimal
- **Système de recommandation** : Content-Based + Collaborative Filtering + règles santé

### Pipeline Airflow/Astro

- **DAG 1** : Import initial des recettes via API Edamam
- **DAG 2** : Mise à jour hebdomadaire et audit
- **DAG 3** : Monitoring IA (dérive, anomalies, alertes)

## 📚 Documentation

Consultez le dossier [`docs/`](docs/README.md) pour la documentation complète :

- [Architecture technique](docs/architecture.md)
- [Endpoints API](docs/api_endpoints.md)
- [Schéma de base de données](docs/database_schema.md)
- [Pipeline Machine Learning](docs/ml_pipeline.md)
- [Pipelines Airflow](docs/airflow_pipelines.md)
- [Pages Frontend](docs/frontend_pages.md)
- [Guide d'installation](docs/installation.md)
- [Guide de déploiement](docs/deployment.md)

## 🛠️ Technologies utilisées

### Backend
- **FastAPI** : Framework web moderne et rapide
- **PostgreSQL** : Base de données relationnelle
- **SQLAlchemy** : ORM Python
- **JWT** : Authentification sécurisée
- **bcrypt** : Hashage des mots de passe
- **XGBoost** : Modèle ML pour TDEE

### Frontend
- **React** : Bibliothèque UI
- **Tailwind CSS** : Framework CSS
- **Chart.js** : Graphiques et visualisations
- **Vite** : Build tool moderne

### MLOps/DataOps
- **Airflow/Astro** : Orchestration de workflows
- **Docker** : Conteneurisation
- **GitHub Actions** : CI/CD
- **MLFlow** : Suivi des expériences ML (optionnel)

## 📦 Installation

Voir le [guide d'installation](docs/installation.md) pour les instructions détaillées.

### Prérequis

- Docker et Docker Compose
- Python 3.9+
- Node.js 18+
- PostgreSQL 15+
- Compte Edamam API (APP_ID et APP_KEY)

### Démarrage rapide

```bash
# Cloner le projet
git clone <repository-url>
cd assistant_nutritionnelAI

# Configurer les variables d'environnement
cp backend/.env.example backend/.env
# Éditer backend/.env avec vos clés Edamam

# Démarrer avec Docker Compose
docker-compose up -d

# L'application sera accessible sur :
# - Frontend : http://localhost:3000
# - Backend API : http://localhost:8000
# - Documentation API : http://localhost:8000/docs
# - Airflow : http://localhost:8080
```

## 🔐 Configuration

### Variables d'environnement

Créez un fichier `backend/.env` avec les variables suivantes :

```env
# Base de données
DATABASE_URL=postgresql://user:password@db:5432/nutrition_db

# JWT
SECRET_KEY=votre_cle_secrete_jwt
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API Edamam
EDAMAM_APP_ID=votre_app_id_edamam
EDAMAM_APP_KEY=votre_app_key_edamam

# Mode Debug
DEBUG=True
```

### Configuration Airflow

Les variables Airflow doivent être configurées dans l'interface web ou via les Variables Airflow :
- `EDAMAM_APP_ID`
- `EDAMAM_APP_KEY`

## 🧪 Tests

```bash
# Tests backend
cd backend
pytest tests/

# Tests frontend
cd frontend
npm test
```

## 📊 Structure du projet

```
assistant_nutritionnelAI/
├── backend/              # API FastAPI
│   ├── app/
│   │   ├── models/       # Modèles SQLAlchemy
│   │   ├── routers/      # Routes API
│   │   ├── services/     # Services métier
│   │   ├── schemas/      # Schémas Pydantic
│   │   └── ml_models/    # Modèles ML
│   └── tests/            # Tests unitaires
├── frontend/             # Application React
│   ├── src/
│   │   ├── components/   # Composants React
│   │   ├── pages/        # Pages de l'application
│   │   └── services/     # Services API
├── airflow/              # DAGs Airflow
│   ├── dags/             # DAGs d'orchestration
│   ├── plugins/          # Opérateurs personnalisés
│   └── include/          # Fichiers SQL et config
├── ml/                   # Scripts ML
│   ├── training_scripts/ # Scripts d'entraînement
│   └── saved_models/     # Modèles sauvegardés
├── docs/                 # Documentation
└── docker-compose.yml    # Configuration Docker
```

## 🤝 Contribution

Les contributions sont les bienvenues ! Veuillez :
1. Fork le projet
2. Créer une branche pour votre fonctionnalité
3. Commiter vos changements
4. Pousser vers la branche
5. Ouvrir une Pull Request

## 📝 Licence

[Spécifier la licence]

## 👥 Auteurs

[Spécifier les auteurs]

## 📞 Support

Pour toute question ou problème, veuillez ouvrir une issue sur le repository.

