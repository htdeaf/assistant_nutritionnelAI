# 📚 Documentation - Assistant Nutritionnel IA

Bienvenue dans la documentation complète de l'Assistant Nutritionnel IA Personnalisé (Version Edamam).

## 📖 Table des matières

### 1. Architecture et Conception
- [Architecture technique](architecture.md) - Vue d'ensemble de l'architecture système
- [Schéma de base de données](database_schema.md) - Structure complète de la base de données

### 2. API et Backend
- [Endpoints API](api_endpoints.md) - Documentation complète de l'API REST

### 3. Machine Learning
- [Pipeline Machine Learning](ml_pipeline.md) - Modèles IA, entraînement et prédiction

### 4. DataOps/MLOps
- [Pipelines Airflow](airflow_pipelines.md) - Orchestration des workflows de données

### 5. Frontend
- [Pages Frontend](frontend_pages.md) - Documentation des pages et composants React

### 6. Guides pratiques
- [Guide d'installation](installation.md) - Installation et configuration du projet
- [Guide de déploiement](deployment.md) - Déploiement en production

## 🎯 Vue d'ensemble du système

L'Assistant Nutritionnel IA est un système complet composé de quatre blocs majeurs :

1. **Application Web** (Frontend + Backend)
   - Interaction utilisateur
   - Graphiques et visualisations
   - Plans alimentaires personnalisés

2. **Base de données PostgreSQL**
   - Recettes Edamam
   - Utilisateurs et profils
   - Résultats d'analyses médicales
   - Plans alimentaires générés

3. **Pipeline IA (Machine Learning)**
   - Modèle TDEE (XGBoost)
   - Classification du régime optimal
   - Système de recommandation alimentaire

4. **Pipeline MLOps/DataOps (Airflow/Astro)**
   - Import automatisé des recettes via Edamam APIs
   - Mise à jour des données nutritionnelles
   - Monitoring IA

## 🔄 Flux de données

```
Utilisateur → Frontend → Backend API → Base de données
                                    ↓
                              Pipeline IA
                                    ↓
                              Recommandations
                                    ↓
                              Plan alimentaire
                                    ↓
                              Liste de courses

Airflow DAGs → API Edamam → Transformation → Base de données
```

## 📋 Cahier des charges

Cette documentation est basée sur le cahier des charges complet du projet. Chaque section détaille l'implémentation des fonctionnalités décrites dans le cahier des charges.

## 🚀 Démarrage rapide

1. Consultez le [Guide d'installation](installation.md) pour configurer l'environnement
2. Lisez l'[Architecture technique](architecture.md) pour comprendre le système
3. Explorez les [Endpoints API](api_endpoints.md) pour l'intégration
4. Consultez le [Pipeline ML](ml_pipeline.md) pour comprendre les modèles IA

## 📞 Support

Pour toute question sur la documentation, veuillez ouvrir une issue sur le repository.
