# 🏗️ Architecture Technique - Assistant Nutritionnel IA

## Vue d'ensemble

L'Assistant Nutritionnel IA est une application complète basée sur une architecture microservices avec séparation claire des responsabilités entre le frontend, le backend, la base de données et les pipelines de données.

## Architecture globale

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (React)                          │
│  - Pages utilisateur                                         │
│  - Graphiques (Chart.js)                                     │
│  - Gestion d'état                                            │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/REST
┌──────────────────────▼──────────────────────────────────────┐
│              BACKEND API (FastAPI)                           │
│  - Authentification JWT                                      │
│  - Routers API                                               │
│  - Services métier                                           │
│  - Modèles ML (TDEE, Classification, Recommandation)         │
└──────────────────────┬──────────────────────────────────────┘
                       │ SQLAlchemy ORM
┌──────────────────────▼──────────────────────────────────────┐
│          BASE DE DONNÉES (PostgreSQL)                        │
│  - users, profiles, medical_records                          │
│  - recipes, ingredients, recipe_ingredients                  │
│  - meal_plans, feedback, tdee_records                       │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│         PIPELINE AIRFLOW/ASTRO                               │
│  - DAG Import Recettes (Edamam API)                         │
│  - DAG Mise à jour hebdomadaire                             │
│  - DAG Monitoring IA                                         │
└──────────────────────┬──────────────────────────────────────┘
                       │ API Calls
┌──────────────────────▼──────────────────────────────────────┐
│              API EDMAM                                       │
│  - Recipe Search API                                         │
│  - Food Database API                                         │
└─────────────────────────────────────────────────────────────┘
```

## Composants principaux

### 1. Frontend (React + Tailwind CSS)

**Technologies :**
- React 18+
- Vite (build tool)
- Tailwind CSS (styling)
- Chart.js (graphiques)
- Axios (requêtes HTTP)

**Structure :**
```
frontend/src/
├── components/        # Composants réutilisables
│   ├── Card.jsx
│   ├── Navbar.jsx
│   └── RecipeCard.jsx
├── pages/            # Pages de l'application
│   ├── Home.jsx
│   ├── Login.jsx
│   ├── Register.jsx
│   ├── Profile.jsx
│   ├── MedicalData.jsx
│   ├── TDEE.jsx
│   ├── Recommendation.jsx
│   └── Plan.jsx
├── services/         # Services API
│   ├── api.js
│   └── auth.js
└── styles/           # Styles globaux
    └── tailwind.css
```

**Fonctionnalités :**
- Interface utilisateur responsive
- Authentification (login/register)
- Visualisation des données (graphiques TDEE)
- Affichage des plans alimentaires
- Gestion des listes de courses

### 2. Backend (FastAPI)

**Technologies :**
- FastAPI (framework web)
- SQLAlchemy (ORM)
- Pydantic (validation)
- JWT (authentification)
- bcrypt (hashage)
- XGBoost (modèle ML)

**Structure :**
```
backend/app/
├── main.py              # Point d'entrée FastAPI
├── config.py            # Configuration (variables d'env)
├── database/
│   └── db.py            # Connexion DB
├── models/              # Modèles SQLAlchemy
│   ├── user.py
│   ├── profile.py
│   ├── medical.py
│   ├── recipe.py
│   ├── ingredient.py
│   └── plan.py
├── routers/             # Routes API
│   ├── auth.py
│   ├── users.py
│   ├── profiles.py
│   ├── tdee.py
│   ├── recommendation.py
│   └── recipes.py
├── services/            # Services métier
│   ├── edamam_api.py
│   ├── tdee_predictor.py
│   ├── recommender.py
│   ├── nutrition_rules.py
│   └── user_service.py
├── schemas/             # Schémas Pydantic
│   ├── user_schema.py
│   ├── profile_schema.py
│   ├── tdee_schema.py
│   └── plan_schema.py
└── ml_models/           # Modèles ML sauvegardés
    └── feature_encoder.json
```

**Fonctionnalités principales :**
- Authentification JWT
- Gestion des utilisateurs et profils
- Calcul TDEE via modèle XGBoost
- Classification de régime
- Système de recommandation (Content-Based + Collaborative)
- Intégration API Edamam

### 3. Base de données (PostgreSQL)

**Tables principales :**

- **users** : Comptes utilisateurs
- **profiles** : Profils utilisateurs (âge, sexe, poids, taille, activité, objectif, allergies, contraintes)
- **medical_records** : Analyses médicales (glycémie, cholestérol, vitamine D, tension, triglycérides)
- **recipes** : Recettes Edamam (calories, macros, instructions, image)
- **ingredients** : Ingrédients
- **recipe_ingredients** : Relation Many-to-Many recettes-ingrédients
- **meal_plans** : Plans alimentaires générés
- **feedback** : Retours utilisateurs (likes/dislikes)
- **tdee_records** : Historique des calculs TDEE

Voir [Schéma de base de données](database_schema.md) pour plus de détails.

### 4. Pipeline IA (Machine Learning)

**Modèles :**

1. **Modèle TDEE (XGBoost)**
   - Entrée : profil utilisateur (âge, sexe, poids, taille, activité)
   - Sortie : calories nécessaires par jour
   - Stockage : `tdee_records`

2. **Modèle Classification de Régime**
   - Entrée : profil + analyses médicales + objectif
   - Sortie : type de régime (low-carb, mediterranean, high-protein, keto, vegan, diabetic-friendly)
   - Algorithme : Classification supervisée

3. **Système de Recommandation**
   - **Content-Based** : Similarité basée sur macros, ingrédients, cuisine
   - **Collaborative Filtering** : Basé sur likes/dislikes et comportements similaires
   - **Hybrid System** : Combinaison des deux approches
   - **Règles santé** : Application de contraintes médicales

Voir [Pipeline Machine Learning](ml_pipeline.md) pour plus de détails.

### 5. Pipeline MLOps/DataOps (Airflow/Astro)

**DAGs :**

1. **DAG 1 - Import Initial des Recettes**
   - Authentification Edamam (APP_ID, APP_KEY)
   - Recherche recettes via Recipe Search API
   - Extraction nutritionnelle via Food Database API
   - Transformation et insertion SQL

2. **DAG 2 - Mise à jour hebdomadaire**
   - Recherche nouvelles recettes
   - Comparaison API ↔ DB
   - Mise à jour nutritionnelle
   - Correction images manquantes

3. **DAG 3 - Monitoring IA**
   - Dérive modèle TDEE
   - Anomalies calories
   - Valeurs manquantes
   - Alertes (Slack/Email)

Voir [Pipelines Airflow](airflow_pipelines.md) pour plus de détails.

## Flux de données

### Flux utilisateur standard

```
1. Utilisateur s'inscrit/se connecte
   ↓
2. Remplit son profil (âge, sexe, poids, taille, activité, objectif)
   ↓
3. Saisit ses analyses médicales (optionnel)
   ↓
4. Système calcule TDEE via modèle XGBoost
   ↓
5. Système classe le régime optimal
   ↓
6. Système génère plan alimentaire (Content-Based + Collaborative)
   ↓
7. Utilisateur consulte plan et génère liste de courses
   ↓
8. Utilisateur donne feedback (like/dislike)
   ↓
9. Feedback améliore le Collaborative Filtering
```

### Flux import recettes (Airflow)

```
1. DAG déclenché (manuel ou schedule)
   ↓
2. Authentification Edamam
   ↓
3. Recherche recettes (Recipe Search API)
   ↓
4. Pour chaque recette :
   - Extraction nutritionnelle (Food Database API)
   - Transformation données
   - Insertion DB (recipes, ingredients, recipe_ingredients)
   ↓
5. Logs et monitoring
```

## Sécurité

### Authentification
- **JWT** : Tokens d'accès avec expiration
- **bcrypt** : Hashage des mots de passe (salt rounds: 12)
- **HTTPS** : En production (obligatoire)

### Autorisation
- Rôles utilisateurs (user, admin)
- Middleware de vérification JWT
- Validation des entrées (Pydantic)

### Données sensibles
- Variables d'environnement (`.env`)
- Secrets Manager (production)
- Pas de stockage de mots de passe en clair

## Performance

### Optimisations backend
- **Connection pooling** : SQLAlchemy
- **Cache** : Redis (optionnel, pour recommandations)
- **Async** : FastAPI async/await
- **Pagination** : Pour grandes listes

### Optimisations base de données
- **Indexes** : Sur colonnes fréquemment requêtées
- **Relations** : Optimisation des jointures
- **Partitioning** : Pour tables volumineuses (optionnel)

### Optimisations frontend
- **Lazy loading** : Composants React
- **Code splitting** : Vite
- **Memoization** : React.memo, useMemo

## Monitoring et Logging

### Logging
- **Backend** : Python logging (fichiers + console)
- **Frontend** : Console + Sentry (optionnel)
- **Airflow** : Logs intégrés Astro UI

### Monitoring
- **Health checks** : Endpoints `/health`
- **Métriques** : Prometheus (optionnel)
- **Alertes** : Slack/Email via Airflow

## Déploiement

### Environnements
- **Development** : Docker Compose local
- **Staging** : Environnement de test
- **Production** : Cloud (AWS/GCP/Azure)

### Conteneurisation
- **Docker** : Images pour chaque service
- **Docker Compose** : Orchestration locale
- **Kubernetes** : Production (optionnel)

Voir [Guide de déploiement](deployment.md) pour plus de détails.

## Évolutivité

### Scalabilité horizontale
- **Backend** : Plusieurs instances FastAPI (load balancer)
- **Base de données** : Réplication PostgreSQL
- **Frontend** : CDN pour assets statiques

### Scalabilité verticale
- Augmentation ressources (CPU, RAM)
- Optimisation requêtes SQL
- Cache Redis pour recommandations

## Technologies et dépendances

### Backend
- Python 3.9+
- FastAPI 0.104+
- SQLAlchemy 2.0+
- XGBoost 2.0+
- Pydantic 2.0+

### Frontend
- Node.js 18+
- React 18+
- Vite 5+
- Tailwind CSS 3+
- Chart.js 4+

### Infrastructure
- PostgreSQL 15+
- Docker 24+
- Docker Compose 2+
- Airflow 2.8+ / Astro

## Prochaines étapes

- [ ] Intégration Redis pour cache
- [ ] Tests d'intégration complets
- [ ] CI/CD avec GitHub Actions
- [ ] Monitoring avec Prometheus/Grafana
- [ ] Documentation API interactive (Swagger/OpenAPI)

