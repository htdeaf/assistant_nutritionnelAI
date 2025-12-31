# 📡 Documentation des Endpoints API

Documentation complète de l'API REST de l'Assistant Nutritionnel IA.

**Base URL** : `http://localhost:8000` (développement)  
**Version** : 1.0.0  
**Format** : JSON

## 🔐 Authentification

L'API utilise l'authentification JWT (JSON Web Tokens). La plupart des endpoints nécessitent un token d'accès dans le header :

```
Authorization: Bearer <access_token>
```

### POST `/auth/register`

Inscription d'un nouvel utilisateur.

**Request Body :**
```json
{
  "email": "user@example.com",
  "password": "secure_password",
  "name": "John Doe"
}
```

**Response (201 Created) :**
```json
{
  "message": "Inscription réussie",
  "user_id": 1
}
```

**Erreurs :**
- `400 Bad Request` : Email déjà enregistré

---

### POST `/auth/login`

Connexion et obtention d'un token JWT.

**Request Body :**
```json
{
  "email": "user@example.com",
  "password": "secure_password"
}
```

**Response (200 OK) :**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Erreurs :**
- `401 Unauthorized` : Identifiants invalides

---

## 👤 Utilisateurs

### GET `/users/me`

Récupère les informations de l'utilisateur connecté.

**Headers :**
```
Authorization: Bearer <token>
```

**Response (200 OK) :**
```json
{
  "id": 1,
  "email": "user@example.com",
  "is_active": true
}
```

---

### GET `/users/{user_id}`

Récupère les informations d'un utilisateur spécifique (admin uniquement).

**Headers :**
```
Authorization: Bearer <token>
```

**Response (200 OK) :**
```json
{
  "id": 1,
  "email": "user@example.com",
  "is_active": true
}
```

---

## 🧬 Profils

### GET `/profiles/me`

Récupère le profil de l'utilisateur connecté.

**Headers :**
```
Authorization: Bearer <token>
```

**Response (200 OK) :**
```json
{
  "id": 1,
  "user_id": 1,
  "age": 30,
  "gender": "male",
  "weight": 75.5,
  "height": 180.0,
  "activity_level": "moderate",
  "goal": "loss",
  "allergies": "nuts, shellfish",
  "dietary_restrictions": "halal",
  "predicted_tdee": 2200.0
}
```

---

### POST `/profiles/`

Crée ou met à jour le profil utilisateur.

**Headers :**
```
Authorization: Bearer <token>
```

**Request Body :**
```json
{
  "age": 30,
  "gender": "male",
  "weight": 75.5,
  "height": 180.0,
  "activity_level": "moderate",
  "goal": "loss",
  "allergies": "nuts, shellfish",
  "dietary_restrictions": "halal"
}
```

**Response (200 OK) :**
```json
{
  "id": 1,
  "user_id": 1,
  "age": 30,
  "gender": "male",
  "weight": 75.5,
  "height": 180.0,
  "activity_level": "moderate",
  "goal": "loss",
  "allergies": "nuts, shellfish",
  "dietary_restrictions": "halal",
  "predicted_tdee": null
}
```

---

### PUT `/profiles/{profile_id}`

Met à jour un profil existant.

**Headers :**
```
Authorization: Bearer <token>
```

**Request Body :** (même format que POST)

**Response (200 OK) :** (même format que GET)

---

## 🧪 Analyses médicales

### GET `/medical/records`

Récupère toutes les analyses médicales de l'utilisateur connecté.

**Headers :**
```
Authorization: Bearer <token>
```

**Response (200 OK) :**
```json
[
  {
    "id": 1,
    "user_id": 1,
    "blood_sugar": 95.0,
    "cholesterol_ldl": 120.0,
    "cholesterol_hdl": 60.0,
    "vitamin_d": 35.0,
    "blood_pressure_systolic": 120,
    "blood_pressure_diastolic": 80,
    "triglycerides": 150.0,
    "date_recorded": "2025-01-15T10:30:00"
  }
]
```

---

### POST `/medical/records`

Ajoute une nouvelle analyse médicale.

**Headers :**
```
Authorization: Bearer <token>
```

**Request Body :**
```json
{
  "blood_sugar": 95.0,
  "cholesterol_ldl": 120.0,
  "cholesterol_hdl": 60.0,
  "vitamin_d": 35.0,
  "blood_pressure_systolic": 120,
  "blood_pressure_diastolic": 80,
  "triglycerides": 150.0
}
```

**Response (201 Created) :**
```json
{
  "id": 1,
  "user_id": 1,
  "blood_sugar": 95.0,
  "cholesterol_ldl": 120.0,
  "cholesterol_hdl": 60.0,
  "vitamin_d": 35.0,
  "blood_pressure_systolic": 120,
  "blood_pressure_diastolic": 80,
  "triglycerides": 150.0,
  "date_recorded": "2025-01-15T10:30:00"
}
```

---

## 📊 TDEE (Total Daily Energy Expenditure)

### POST `/tdee/predict`

Calcule le TDEE (calories nécessaires par jour) via le modèle XGBoost.

**Headers :**
```
Authorization: Bearer <token>
```

**Request Body :**
```json
{
  "age": 30,
  "gender": "male",
  "weight": 75.5,
  "height": 180.0,
  "activity_level": "moderate"
}
```

**Response (200 OK) :**
```json
{
  "tdee": 2200.5,
  "message": "Calcul TDEE réussi. Utilisez cette valeur pour définir vos calories quotidiennes."
}
```

**Erreurs :**
- `500 Internal Server Error` : Erreur de prédiction (modèle non chargé, données invalides)

---

### GET `/tdee/history`

Récupère l'historique des calculs TDEE de l'utilisateur.

**Headers :**
```
Authorization: Bearer <token>
```

**Response (200 OK) :**
```json
[
  {
    "id": 1,
    "user_id": 1,
    "tdee_value": 2200.5,
    "date_calculated": "2025-01-15T10:30:00"
  }
]
```

---

## 🍽️ Recettes

### GET `/recipes/`

Récupère une liste de recettes avec filtres optionnels.

**Query Parameters :**
- `query` (string, optional) : Recherche par nom
- `diet` (string, optional) : Type de régime (low-carb, mediterranean, high-protein, keto, vegan, diabetic-friendly)
- `health` (string, optional) : Labels santé (gluten-free, halal, vegan)
- `calories_min` (float, optional) : Calories minimum
- `calories_max` (float, optional) : Calories maximum
- `limit` (int, optional, default: 20) : Nombre de résultats
- `offset` (int, optional, default: 0) : Pagination

**Response (200 OK) :**
```json
{
  "total": 150,
  "limit": 20,
  "offset": 0,
  "recipes": [
    {
      "id": 1,
      "api_id": "edamam_123",
      "title": "Salade méditerranéenne",
      "calories": 350.0,
      "protein": 15.0,
      "fat": 20.0,
      "carbs": 30.0,
      "image_url": "https://example.com/image.jpg",
      "is_vegan": true,
      "is_gluten_free": true
    }
  ]
}
```

---

### GET `/recipes/{recipe_id}`

Récupère les détails d'une recette spécifique.

**Response (200 OK) :**
```json
{
  "id": 1,
  "api_id": "edamam_123",
  "title": "Salade méditerranéenne",
  "calories": 350.0,
  "protein": 15.0,
  "fat": 20.0,
  "carbs": 30.0,
  "instructions": "1. Couper les légumes...",
  "image_url": "https://example.com/image.jpg",
  "is_vegan": true,
  "is_gluten_free": true,
  "ingredients": [
    {
      "id": 1,
      "name": "Tomate",
      "amount": 200.0,
      "unit": "g"
    }
  ]
}
```

---

## 🥗 Recommandations et Plans alimentaires

### POST `/recommendation/generate_plan`

Génère un plan alimentaire personnalisé (quotidien, hebdomadaire ou mensuel).

**Headers :**
```
Authorization: Bearer <token>
```

**Request Body :**
```json
{
  "duration": "weekly",
  "target_calories": 2200.0,
  "diet_type": "mediterranean"
}
```

**Response (200 OK) :**
```json
{
  "plan_id": 1,
  "user_id": 1,
  "duration": "weekly",
  "target_calories": 2200.0,
  "diet_type": "mediterranean",
  "generated_at": "2025-01-15T10:30:00",
  "days": [
    {
      "day": 1,
      "date": "2025-01-15",
      "meals": [
        {
          "meal_type": "breakfast",
          "recipe_id": 1,
          "recipe_title": "Salade méditerranéenne",
          "calories": 350.0,
          "protein": 15.0,
          "fat": 20.0,
          "carbs": 30.0
        }
      ],
      "total_calories": 2200.0,
      "total_protein": 120.0,
      "total_fat": 80.0,
      "total_carbs": 200.0
    }
  ]
}
```

**Erreurs :**
- `404 Not Found` : Profil ou TDEE non trouvé
- `500 Internal Server Error` : Erreur lors de la génération

---

### GET `/recommendation/classify_diet`

Classifie le régime optimal pour l'utilisateur.

**Headers :**
```
Authorization: Bearer <token>
```

**Response (200 OK) :**
```json
{
  "diet_type": "mediterranean",
  "confidence": 0.85,
  "reasoning": "Basé sur vos analyses médicales et votre objectif de perte de poids"
}
```

---

### GET `/recommendation/plans`

Récupère l'historique des plans alimentaires de l'utilisateur.

**Headers :**
```
Authorization: Bearer <token>
```

**Query Parameters :**
- `limit` (int, optional, default: 10)
- `offset` (int, optional, default: 0)

**Response (200 OK) :**
```json
[
  {
    "plan_id": 1,
    "generated_at": "2025-01-15T10:30:00",
    "duration": "weekly",
    "target_calories": 2200.0
  }
]
```

---

## 🛒 Liste de courses

### GET `/plans/{plan_id}/shopping_list`

Génère la liste de courses pour un plan alimentaire.

**Headers :**
```
Authorization: Bearer <token>
```

**Query Parameters :**
- `format` (string, optional, default: "json") : Format de sortie (json, pdf, excel)

**Response (200 OK) - JSON :**
```json
{
  "plan_id": 1,
  "ingredients": [
    {
      "name": "Tomate",
      "total_amount": 500.0,
      "unit": "g",
      "recipes": ["Salade méditerranéenne", "Ratatouille"]
    }
  ],
  "total_items": 15
}
```

**Response (200 OK) - PDF/Excel :**
Fichier binaire téléchargeable

---

## 👍 Feedback

### POST `/feedback/`

Ajoute un feedback (like/dislike) pour une recette.

**Headers :**
```
Authorization: Bearer <token>
```

**Request Body :**
```json
{
  "recipe_id": 1,
  "rating": 5,
  "comment": "Excellent !"
}
```

**Response (201 Created) :**
```json
{
  "id": 1,
  "user_id": 1,
  "recipe_id": 1,
  "rating": 5,
  "comment": "Excellent !",
  "created_at": "2025-01-15T10:30:00"
}
```

---

### POST `/feedback/replace_recipe`

Remplace une recette dans un plan alimentaire.

**Headers :**
```
Authorization: Bearer <token>
```

**Request Body :**
```json
{
  "plan_id": 1,
  "day": 1,
  "meal_type": "breakfast",
  "old_recipe_id": 1,
  "new_recipe_id": 2
}
```

**Response (200 OK) :**
```json
{
  "message": "Recette remplacée avec succès",
  "new_recipe": {
    "id": 2,
    "title": "Nouvelle recette",
    "calories": 300.0
  }
}
```

---

## 📊 Statistiques

### GET `/stats/dashboard`

Récupère les statistiques du tableau de bord utilisateur.

**Headers :**
```
Authorization: Bearer <token>
```

**Response (200 OK) :**
```json
{
  "total_plans": 5,
  "total_recipes_tried": 25,
  "average_rating": 4.2,
  "current_tdee": 2200.5,
  "weight_progress": [
    {"date": "2025-01-01", "weight": 75.0},
    {"date": "2025-01-15", "weight": 74.5}
  ]
}
```

---

## ⚠️ Codes d'erreur

- `400 Bad Request` : Requête invalide
- `401 Unauthorized` : Token manquant ou invalide
- `403 Forbidden` : Accès refusé
- `404 Not Found` : Ressource non trouvée
- `422 Unprocessable Entity` : Erreur de validation
- `500 Internal Server Error` : Erreur serveur

## 📝 Notes

- Tous les timestamps sont au format ISO 8601 (UTC)
- Les valeurs nutritionnelles sont en grammes (sauf calories en kcal)
- La pagination utilise `limit` et `offset`
- Les tokens JWT expirent après 30 minutes (configurable)

## 🔗 Documentation interactive

Consultez la documentation interactive Swagger/OpenAPI à :
- **Développement** : `http://localhost:8000/docs`
- **ReDoc** : `http://localhost:8000/redoc`
