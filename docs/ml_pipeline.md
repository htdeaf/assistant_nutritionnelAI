# 🤖 Pipeline Machine Learning

Documentation complète du pipeline Machine Learning de l'Assistant Nutritionnel IA.

## Vue d'ensemble

Le pipeline ML comprend trois modèles principaux :
1. **Modèle TDEE** : Prédiction des calories nécessaires (XGBoost)
2. **Classification de Régime** : Sélection du type de régime optimal
3. **Système de Recommandation** : Content-Based + Collaborative Filtering

## 1. Modèle TDEE (Total Daily Energy Expenditure)

### Objectif

Prédire les calories nécessaires par jour pour un utilisateur en fonction de son profil (âge, sexe, poids, taille, niveau d'activité).

### Architecture

**Modèle :** XGBoost Regressor  
**Type :** Régression supervisée  
**Entrée :** Features numériques et catégorielles  
**Sortie :** Valeur TDEE (calories/jour)

### Features d'entrée

| Feature | Type | Description | Normalisation |
|---------|------|-------------|---------------|
| `age` | Numérique | Âge en années | Min-Max (0-100) |
| `gender` | Catégoriel | Sexe (male=0, female=1) | One-Hot Encoding |
| `weight` | Numérique | Poids en kg | Min-Max (40-150) |
| `height` | Numérique | Taille en cm | Min-Max (140-220) |
| `activity_level` | Catégoriel | Niveau d'activité | One-Hot Encoding |
| `bmi` | Numérique | Calculé (weight/height²) | Min-Max |

**Niveaux d'activité :**
- `sedentary` : Peu ou pas d'exercice
- `light` : Exercice léger 1-3 jours/semaine
- `moderate` : Exercice modéré 3-5 jours/semaine
- `active` : Exercice intense 6-7 jours/semaine
- `athlete` : Exercice très intense, travail physique

### Préprocessing

```python
# Exemple de preprocessing
def preprocess_tdee_features(profile_data):
    features = {
        'age': profile_data['age'],
        'gender': 0 if profile_data['gender'] == 'male' else 1,
        'weight': profile_data['weight'],
        'height': profile_data['height'],
        'bmi': profile_data['weight'] / (profile_data['height']/100)**2,
        'activity_level_sedentary': 1 if profile_data['activity_level'] == 'sedentary' else 0,
        'activity_level_light': 1 if profile_data['activity_level'] == 'light' else 0,
        'activity_level_moderate': 1 if profile_data['activity_level'] == 'moderate' else 0,
        'activity_level_active': 1 if profile_data['activity_level'] == 'active' else 0,
        'activity_level_athlete': 1 if profile_data['activity_level'] == 'athlete' else 0,
    }
    return features
```

### Entraînement

**Dataset :** Données historiques d'utilisateurs avec TDEE calculé (formule de Mifflin-St Jeor ou données réelles)

**Hyperparamètres XGBoost :**
```python
params = {
    'n_estimators': 100,
    'max_depth': 6,
    'learning_rate': 0.1,
    'subsample': 0.8,
    'colsample_bytree': 0.8,
    'reg_alpha': 0.1,
    'reg_lambda': 1.0,
    'random_state': 42
}
```

**Métriques d'évaluation :**
- MAE (Mean Absolute Error)
- RMSE (Root Mean Squared Error)
- R² Score

**Objectif :** MAE < 100 calories

### Utilisation

```python
from app.services.tdee_predictor import predict_tdee

# Prédiction
tdee_input = {
    'age': 30,
    'gender': 'male',
    'weight': 75.5,
    'height': 180.0,
    'activity_level': 'moderate'
}

tdee_value = predict_tdee(tdee_input)
# Retourne : 2200.5 (calories/jour)
```

### Stockage

Les prédictions sont stockées dans la table `tdee_records` pour :
- Historique
- Amélioration du modèle (feedback loop)
- Analyse de dérive

---

## 2. Classification de Régime

### Objectif

Classifier le type de régime optimal pour un utilisateur en fonction de son profil, analyses médicales et objectif.

### Types de régimes

1. **low-carb** : Régime faible en glucides
2. **mediterranean** : Régime méditerranéen
3. **high-protein** : Régime riche en protéines
4. **keto** : Régime cétogène
5. **vegan** : Régime végétalien
6. **diabetic-friendly** : Régime adapté au diabète

### Architecture

**Modèle :** Random Forest Classifier ou Gradient Boosting  
**Type :** Classification supervisée  
**Entrée :** Profil + Analyses médicales + Objectif  
**Sortie :** Type de régime (probabilité pour chaque classe)

### Features d'entrée

| Feature | Type | Description |
|---------|------|-------------|
| `age` | Numérique | Âge |
| `gender` | Catégoriel | Sexe |
| `bmi` | Numérique | IMC |
| `goal` | Catégoriel | Objectif (loss, maintenance, gain) |
| `blood_sugar` | Numérique | Glycémie (mg/dL) |
| `cholesterol_ldl` | Numérique | Cholestérol LDL |
| `cholesterol_hdl` | Numérique | Cholestérol HDL |
| `has_diabetes` | Booléen | Diabète détecté (glycémie > 126) |
| `has_high_cholesterol` | Booléen | Cholestérol élevé (LDL > 130) |
| `dietary_restrictions` | Catégoriel | Contraintes (vegan, halal, etc.) |

### Règles de classification (basées sur analyses médicales)

```python
def classify_diet_rules(profile, medical_data):
    """
    Règles de classification basées sur les analyses médicales.
    """
    diet_type = None
    
    # Diabète → diabetic-friendly
    if medical_data.get('blood_sugar', 0) > 126:
        diet_type = 'diabetic-friendly'
    
    # Cholestérol élevé → mediterranean ou low-carb
    elif medical_data.get('cholesterol_ldl', 0) > 130:
        diet_type = 'mediterranean' if profile['goal'] == 'maintenance' else 'low-carb'
    
    # Objectif perte de poids → low-carb ou high-protein
    elif profile['goal'] == 'loss':
        diet_type = 'low-carb' if profile['bmi'] > 30 else 'high-protein'
    
    # Contrainte vegan → vegan
    elif 'vegan' in profile.get('dietary_restrictions', ''):
        diet_type = 'vegan'
    
    # Par défaut → mediterranean
    else:
        diet_type = 'mediterranean'
    
    return diet_type
```

### Modèle ML (optionnel, pour affiner)

Si suffisamment de données historiques :
- Entraînement sur choix de régimes réussis
- Features : profil + analyses + objectif
- Target : régime choisi (avec succès mesuré)

### Utilisation

```python
from app.services.lifestyle_score import classify_diet

# Classification
diet_type = classify_diet(profile_data, medical_data)
# Retourne : 'mediterranean'
```

---

## 3. Système de Recommandation

### Architecture hybride

Le système combine trois approches :
1. **Content-Based Filtering** : Similarité basée sur les caractéristiques des recettes
2. **Collaborative Filtering** : Basé sur les préférences d'utilisateurs similaires
3. **Règles santé** : Application de contraintes médicales

### 3.1 Content-Based Filtering

**Principe :** Recommander des recettes similaires à celles que l'utilisateur a aimées.

**Features de similarité :**

| Feature | Type | Poids |
|---------|------|-------|
| `calories` | Numérique | 0.2 |
| `protein` | Numérique | 0.2 |
| `fat` | Numérique | 0.15 |
| `carbs` | Numérique | 0.15 |
| `cuisine_type` | Catégoriel | 0.1 |
| `meal_type` | Catégoriel | 0.1 |
| `ingredients` | Vecteur TF-IDF | 0.1 |

**Algorithme :** Cosine Similarity

```python
def content_based_similarity(recipe1, recipe2):
    """
    Calcule la similarité entre deux recettes.
    """
    # Similarité nutritionnelle (Euclidienne normalisée)
    nutrition_sim = cosine_similarity(
        [recipe1['calories'], recipe1['protein'], recipe1['fat'], recipe1['carbs']],
        [recipe2['calories'], recipe2['protein'], recipe2['fat'], recipe2['carbs']]
    )
    
    # Similarité catégorielle
    cuisine_sim = 1.0 if recipe1['cuisine_type'] == recipe2['cuisine_type'] else 0.0
    meal_sim = 1.0 if recipe1['meal_type'] == recipe2['meal_type'] else 0.0
    
    # Similarité ingrédients (TF-IDF)
    ingredients_sim = cosine_similarity(
        recipe1['ingredients_vector'],
        recipe2['ingredients_vector']
    )
    
    # Score combiné
    score = (
        0.4 * nutrition_sim +
        0.2 * cuisine_sim +
        0.2 * meal_sim +
        0.2 * ingredients_sim
    )
    
    return score
```

### 3.2 Collaborative Filtering

**Principe :** Recommander des recettes appréciées par des utilisateurs similaires.

**Approche :** User-Based Collaborative Filtering

**Algorithme :**
1. Trouver des utilisateurs similaires (basé sur ratings, préférences)
2. Recommander des recettes qu'ils ont aimées

```python
def collaborative_filtering(user_id, n_recommendations=10):
    """
    Recommande des recettes basées sur les préférences d'utilisateurs similaires.
    """
    # 1. Trouver utilisateurs similaires
    similar_users = find_similar_users(user_id)
    
    # 2. Récupérer recettes aimées par ces utilisateurs
    recommended_recipes = []
    for similar_user in similar_users:
        liked_recipes = get_liked_recipes(similar_user['id'])
        recommended_recipes.extend(liked_recipes)
    
    # 3. Calculer scores (fréquence + similarité utilisateur)
    recipe_scores = {}
    for recipe in recommended_recipes:
        score = recipe_scores.get(recipe['id'], 0)
        score += similar_user['similarity'] * recipe['rating']
        recipe_scores[recipe['id']] = score
    
    # 4. Trier et retourner top N
    top_recipes = sorted(recipe_scores.items(), key=lambda x: x[1], reverse=True)[:n_recommendations]
    return [recipe_id for recipe_id, score in top_recipes]
```

### 3.3 Règles santé

**Application de contraintes médicales :**

```python
def apply_health_rules(recipes, profile, medical_data):
    """
    Applique les règles de santé pour filtrer/ajuster les recettes.
    """
    filtered_recipes = []
    
    for recipe in recipes:
        # Règle diabète : < 45g glucides/repas
        if medical_data.get('blood_sugar', 0) > 126:
            if recipe['carbs'] > 45:
                continue
        
        # Règle cholestérol : limiter graisses saturées
        if medical_data.get('cholesterol_ldl', 0) > 130:
            if recipe['fat'] > 30:
                continue
        
        # Règle perte de poids : déficit calorique
        if profile['goal'] == 'loss':
            target_calories = profile['predicted_tdee'] * 0.9  # -10%
            if recipe['calories'] > target_calories / 3:  # Par repas
                continue
        
        # Règle sportif : protéines +
        if profile['activity_level'] in ['active', 'athlete']:
            if recipe['protein'] < 20:
                continue
        
        filtered_recipes.append(recipe)
    
    return filtered_recipes
```

### 3.4 Système hybride

**Combinaison des approches :**

```python
def hybrid_recommendation(user_id, profile, medical_data, n_recommendations=10):
    """
    Système de recommandation hybride.
    """
    # 1. Content-Based
    cb_recipes = content_based_recommendation(user_id, n_recommendations * 2)
    
    # 2. Collaborative Filtering
    cf_recipes = collaborative_filtering(user_id, n_recommendations * 2)
    
    # 3. Combiner et dédupliquer
    all_recipes = list(set(cb_recipes + cf_recipes))
    
    # 4. Appliquer règles santé
    filtered_recipes = apply_health_rules(all_recipes, profile, medical_data)
    
    # 5. Score final (moyenne pondérée)
    final_scores = {}
    for recipe in filtered_recipes:
        cb_score = recipe.get('cb_score', 0)
        cf_score = recipe.get('cf_score', 0)
        final_score = 0.6 * cb_score + 0.4 * cf_score
        final_scores[recipe['id']] = final_score
    
    # 6. Trier et retourner top N
    top_recipes = sorted(final_scores.items(), key=lambda x: x[1], reverse=True)[:n_recommendations]
    return [recipe_id for recipe_id, score in top_recipes]
```

### Génération du plan alimentaire

**Algorithme :**

```python
def generate_meal_plan(user_id, profile, medical_data, duration='weekly'):
    """
    Génère un plan alimentaire personnalisé.
    """
    target_calories = profile['predicted_tdee']
    diet_type = classify_diet(profile, medical_data)
    
    # Ajuster calories selon objectif
    if profile['goal'] == 'loss':
        target_calories *= 0.9  # -10%
    elif profile['goal'] == 'gain':
        target_calories *= 1.1  # +10%
    
    # Générer recommandations
    recommended_recipes = hybrid_recommendation(user_id, profile, medical_data, n_recommendations=50)
    
    # Construire plan (algorithme de bin packing ou optimisation)
    meal_plan = build_meal_plan(
        recipes=recommended_recipes,
        target_calories=target_calories,
        duration=duration,
        diet_type=diet_type
    )
    
    return meal_plan
```

---

## Entraînement et évaluation

### Dataset

**TDEE :**
- Données historiques utilisateurs
- TDEE calculé (formule ou données réelles)
- Minimum 1000 échantillons recommandé

**Classification :**
- Choix de régimes réussis (mesurés par feedback positif)
- Minimum 500 échantillons recommandé

**Recommandation :**
- Ratings utilisateurs (1-5)
- Likes/Dislikes
- Historique des plans

### Pipeline d'entraînement

```bash
# Entraîner modèle TDEE
python ml/training_scripts/train_tdee_model.py

# Évaluer modèle
python ml/training_scripts/evaluate.py --model tdee

# Sauvegarder modèle
# Modèle sauvegardé dans ml/saved_models/
```

### Métriques

**TDEE :**
- MAE < 100 calories
- RMSE < 150 calories
- R² > 0.85

**Classification :**
- Accuracy > 0.75
- F1-Score (macro) > 0.70

**Recommandation :**
- Precision@10 > 0.60
- Recall@10 > 0.50
- NDCG@10 > 0.65

---

## Déploiement

### Modèles sauvegardés

Les modèles sont sauvegardés dans `ml/saved_models/` :
- `tdee_model.pkl` : Modèle XGBoost TDEE
- `diet_classifier.pkl` : Classificateur de régime
- `feature_encoder.json` : Encodage des features

### Chargement en production

```python
import pickle
import json

# Charger modèle TDEE
with open('ml/saved_models/tdee_model.pkl', 'rb') as f:
    tdee_model = pickle.load(f)

# Charger encoder
with open('ml/saved_models/feature_encoder.json', 'r') as f:
    feature_encoder = json.load(f)
```

### Monitoring

- **Dérive modèle** : Comparaison prédictions vs valeurs réelles
- **Performance** : Métriques en temps réel
- **Alertes** : Si MAE > seuil

Voir [Pipelines Airflow](airflow_pipelines.md) pour le monitoring automatisé.

---

## Amélioration continue

### Feedback loop

1. Utilisateurs donnent feedback (ratings, likes/dislikes)
2. Données collectées dans table `feedback`
3. Réentraînement périodique (hebdomadaire/mensuel)
4. A/B testing pour nouveaux modèles

### Stratégies d'amélioration

- **Plus de données** : Collecte continue de feedback
- **Feature engineering** : Nouvelles features (saison, préférences temporelles)
- **Hyperparameter tuning** : Grid search, Bayesian optimization
- **Ensemble methods** : Combinaison de plusieurs modèles

---

## Références

- XGBoost Documentation : https://xgboost.readthedocs.io/
- Recommender Systems : https://www.coursera.org/learn/recommender-systems
- Scikit-learn : https://scikit-learn.org/
