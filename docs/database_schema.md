# 🗄️ Schéma de Base de Données

Documentation complète du schéma de base de données PostgreSQL de l'Assistant Nutritionnel IA.

## Vue d'ensemble

La base de données utilise PostgreSQL 15+ et SQLAlchemy comme ORM. Elle stocke :
- Les utilisateurs et leurs profils
- Les analyses médicales
- Les recettes Edamam et leurs ingrédients
- Les plans alimentaires générés
- Les feedbacks utilisateurs
- L'historique des calculs TDEE

## Diagramme ER (simplifié)

```
users ──┬── profiles
        ├── medical_records
        ├── meal_plans
        ├── feedback
        └── tdee_records

recipes ──┬── recipe_ingredients ── ingredients
          └── feedback
```

## Tables

### 1. `users`

Table principale des utilisateurs.

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Identifiant unique |
| `email` | VARCHAR | UNIQUE, NOT NULL, INDEX | Email de l'utilisateur |
| `hashed_password` | VARCHAR | NOT NULL | Mot de passe hashé (bcrypt) |
| `is_active` | BOOLEAN | DEFAULT TRUE | Statut actif/inactif |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Date de création |
| `updated_at` | TIMESTAMP | DEFAULT NOW() | Date de mise à jour |

**Relations :**
- One-to-One avec `profiles`
- One-to-Many avec `medical_records`
- One-to-Many avec `meal_plans`
- One-to-Many avec `feedback`
- One-to-Many avec `tdee_records`

**Index :**
- `idx_users_email` sur `email`

---

### 2. `profiles`

Profils utilisateurs avec données personnelles et préférences.

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Identifiant unique |
| `user_id` | INTEGER | FOREIGN KEY (users.id), UNIQUE, NOT NULL | Référence utilisateur |
| `age` | INTEGER | NOT NULL | Âge en années |
| `gender` | VARCHAR(20) | NOT NULL | Sexe ('male', 'female', 'other') |
| `weight` | FLOAT | NOT NULL | Poids en kg |
| `height` | FLOAT | NOT NULL | Taille en cm |
| `activity_level` | VARCHAR(50) | NOT NULL | Niveau d'activité ('sedentary', 'moderate', 'athlete') |
| `goal` | VARCHAR(50) | NOT NULL | Objectif ('loss', 'maintenance', 'gain') |
| `allergies` | TEXT | DEFAULT '' | Allergies (séparées par virgule) |
| `dietary_restrictions` | TEXT | DEFAULT '' | Contraintes alimentaires ('vegan', 'halal', 'gluten-free', etc.) |
| `predicted_tdee` | FLOAT | NULLABLE | TDEE calculé (calories/jour) |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Date de création |
| `updated_at` | TIMESTAMP | DEFAULT NOW() | Date de mise à jour |

**Relations :**
- Many-to-One avec `users`

**Index :**
- `idx_profiles_user_id` sur `user_id`

**Contraintes :**
- `age` > 0 et < 150
- `weight` > 0 et < 500
- `height` > 0 et < 300

---

### 3. `medical_records`

Analyses médicales des utilisateurs.

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Identifiant unique |
| `user_id` | INTEGER | FOREIGN KEY (users.id), NOT NULL | Référence utilisateur |
| `blood_sugar` | FLOAT | NULLABLE | Glycémie (mg/dL) |
| `cholesterol_ldl` | FLOAT | NULLABLE | Cholestérol LDL (mg/dL) |
| `cholesterol_hdl` | FLOAT | NULLABLE | Cholestérol HDL (mg/dL) |
| `vitamin_d` | FLOAT | NULLABLE | Vitamine D (ng/mL) |
| `blood_pressure_systolic` | INTEGER | NULLABLE | Tension artérielle systolique (mmHg) |
| `blood_pressure_diastolic` | INTEGER | NULLABLE | Tension artérielle diastolique (mmHg) |
| `triglycerides` | FLOAT | NULLABLE | Triglycérides (mg/dL) |
| `date_recorded` | TIMESTAMP | DEFAULT NOW() | Date de l'analyse |

**Relations :**
- Many-to-One avec `users`

**Index :**
- `idx_medical_records_user_id` sur `user_id`
- `idx_medical_records_date` sur `date_recorded`

---

### 4. `recipes`

Recettes importées depuis l'API Edamam.

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Identifiant unique |
| `api_id` | VARCHAR(100) | UNIQUE, NOT NULL, INDEX | ID Edamam |
| `title` | VARCHAR(255) | NOT NULL, INDEX | Titre de la recette |
| `calories` | FLOAT | NOT NULL | Calories par portion |
| `protein` | FLOAT | NOT NULL | Protéines (g) |
| `fat` | FLOAT | NOT NULL | Lipides (g) |
| `carbs` | FLOAT | NOT NULL | Glucides (g) |
| `fiber` | FLOAT | DEFAULT 0 | Fibres (g) |
| `sugar` | FLOAT | DEFAULT 0 | Sucres (g) |
| `sodium` | FLOAT | DEFAULT 0 | Sodium (mg) |
| `instructions` | TEXT | NULLABLE | Instructions de préparation |
| `image_url` | VARCHAR(500) | NULLABLE | URL de l'image |
| `is_vegan` | BOOLEAN | DEFAULT FALSE | Label vegan |
| `is_gluten_free` | BOOLEAN | DEFAULT FALSE | Label sans gluten |
| `is_halal` | BOOLEAN | DEFAULT FALSE | Label halal |
| `is_diabetic_friendly` | BOOLEAN | DEFAULT FALSE | Label diabétique |
| `cuisine_type` | VARCHAR(100) | NULLABLE | Type de cuisine |
| `meal_type` | VARCHAR(50) | NULLABLE | Type de repas ('breakfast', 'lunch', 'dinner', 'snack') |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Date d'import |
| `updated_at` | TIMESTAMP | DEFAULT NOW() | Date de mise à jour |

**Relations :**
- Many-to-Many avec `ingredients` via `recipe_ingredients`
- One-to-Many avec `feedback`

**Index :**
- `idx_recipes_api_id` sur `api_id`
- `idx_recipes_title` sur `title`
- `idx_recipes_calories` sur `calories`
- `idx_recipes_is_vegan` sur `is_vegan`
- `idx_recipes_is_gluten_free` sur `is_gluten_free`

---

### 5. `ingredients`

Ingrédients des recettes.

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Identifiant unique |
| `name` | VARCHAR(255) | UNIQUE, NOT NULL, INDEX | Nom de l'ingrédient |
| `category` | VARCHAR(100) | NULLABLE | Catégorie (ex: 'vegetable', 'protein', 'grain') |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Date de création |

**Relations :**
- Many-to-Many avec `recipes` via `recipe_ingredients`

**Index :**
- `idx_ingredients_name` sur `name`

---

### 6. `recipe_ingredients`

Table de liaison Many-to-Many entre recettes et ingrédients.

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| `recipe_id` | INTEGER | FOREIGN KEY (recipes.id), PRIMARY KEY | Référence recette |
| `ingredient_id` | INTEGER | FOREIGN KEY (ingredients.id), PRIMARY KEY | Référence ingrédient |
| `amount` | FLOAT | NOT NULL | Quantité |
| `unit` | VARCHAR(50) | NOT NULL | Unité ('g', 'ml', 'cup', etc.) |

**Relations :**
- Many-to-One avec `recipes`
- Many-to-One avec `ingredients`

**Index :**
- `idx_recipe_ingredients_recipe_id` sur `recipe_id`
- `idx_recipe_ingredients_ingredient_id` sur `ingredient_id`

---

### 7. `meal_plans`

Plans alimentaires générés pour les utilisateurs.

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Identifiant unique |
| `user_id` | INTEGER | FOREIGN KEY (users.id), NOT NULL | Référence utilisateur |
| `plan_data` | JSONB | NOT NULL | Données du plan (structure JSON) |
| `target_calories` | FLOAT | NOT NULL | Calories cibles par jour |
| `diet_type` | VARCHAR(50) | NULLABLE | Type de régime |
| `duration` | VARCHAR(20) | NOT NULL | Durée ('daily', 'weekly', 'monthly') |
| `date_generated` | TIMESTAMP | DEFAULT NOW() | Date de génération |
| `start_date` | DATE | NULLABLE | Date de début du plan |
| `end_date` | DATE | NULLABLE | Date de fin du plan |

**Relations :**
- Many-to-One avec `users`

**Index :**
- `idx_meal_plans_user_id` sur `user_id`
- `idx_meal_plans_date_generated` sur `date_generated`

**Structure JSON `plan_data` :**
```json
{
  "days": [
    {
      "day": 1,
      "date": "2025-01-15",
      "meals": [
        {
          "meal_type": "breakfast",
          "recipe_id": 1,
          "calories": 350.0
        }
      ],
      "total_calories": 2200.0
    }
  ]
}
```

---

### 8. `feedback`

Feedbacks utilisateurs sur les recettes.

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Identifiant unique |
| `user_id` | INTEGER | FOREIGN KEY (users.id), NOT NULL | Référence utilisateur |
| `recipe_id` | INTEGER | FOREIGN KEY (recipes.id), NOT NULL | Référence recette |
| `rating` | INTEGER | NOT NULL | Note (1-5) |
| `comment` | TEXT | NULLABLE | Commentaire |
| `is_liked` | BOOLEAN | DEFAULT NULL | Like/Dislike (NULL = pas d'avis) |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Date du feedback |

**Relations :**
- Many-to-One avec `users`
- Many-to-One avec `recipes`

**Index :**
- `idx_feedback_user_id` sur `user_id`
- `idx_feedback_recipe_id` sur `recipe_id`
- `idx_feedback_rating` sur `rating`

**Contraintes :**
- `rating` >= 1 et <= 5

---

### 9. `tdee_records`

Historique des calculs TDEE.

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Identifiant unique |
| `user_id` | INTEGER | FOREIGN KEY (users.id), NOT NULL | Référence utilisateur |
| `tdee_value` | FLOAT | NOT NULL | Valeur TDEE calculée |
| `age` | INTEGER | NOT NULL | Âge utilisé pour le calcul |
| `gender` | VARCHAR(20) | NOT NULL | Sexe utilisé |
| `weight` | FLOAT | NOT NULL | Poids utilisé (kg) |
| `height` | FLOAT | NOT NULL | Taille utilisée (cm) |
| `activity_level` | VARCHAR(50) | NOT NULL | Niveau d'activité utilisé |
| `date_calculated` | TIMESTAMP | DEFAULT NOW() | Date du calcul |

**Relations :**
- Many-to-One avec `users`

**Index :**
- `idx_tdee_records_user_id` sur `user_id`
- `idx_tdee_records_date` sur `date_calculated`

---

## Vues (optionnelles)

### `user_full_profile`

Vue combinant `users`, `profiles` et dernière analyse médicale.

```sql
CREATE VIEW user_full_profile AS
SELECT 
    u.id,
    u.email,
    p.age,
    p.gender,
    p.weight,
    p.height,
    p.activity_level,
    p.goal,
    p.allergies,
    p.dietary_restrictions,
    p.predicted_tdee,
    m.blood_sugar,
    m.cholesterol_ldl,
    m.cholesterol_hdl,
    m.vitamin_d
FROM users u
LEFT JOIN profiles p ON u.id = p.user_id
LEFT JOIN LATERAL (
    SELECT * FROM medical_records
    WHERE user_id = u.id
    ORDER BY date_recorded DESC
    LIMIT 1
) m ON true;
```

---

## Fonctions et Triggers

### Trigger : `update_updated_at`

Met à jour automatiquement `updated_at` lors des modifications.

```sql
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Répéter pour toutes les tables avec updated_at
```

---

## Migrations

Les migrations sont gérées via **Alembic**.

**Commandes principales :**
```bash
# Créer une nouvelle migration
alembic revision --autogenerate -m "Description"

# Appliquer les migrations
alembic upgrade head

# Revenir en arrière
alembic downgrade -1
```

---

## Sécurité

### Bonnes pratiques

1. **Hashage des mots de passe** : bcrypt avec salt rounds = 12
2. **Validation des entrées** : Pydantic schemas
3. **Prévention SQL Injection** : SQLAlchemy ORM (paramètres liés)
4. **Indexes** : Optimisation des requêtes fréquentes
5. **Backups** : Sauvegardes régulières (quotidiennes recommandées)

---

## Performance

### Optimisations

1. **Indexes** : Sur colonnes fréquemment requêtées
2. **Connection pooling** : SQLAlchemy avec pool_size = 10
3. **Requêtes optimisées** : Éviter N+1 queries (eager loading)
4. **Partitioning** : Pour tables volumineuses (optionnel)

### Statistiques

Pour analyser les performances :
```sql
-- Analyser les tables
ANALYZE;

-- Voir les statistiques
SELECT * FROM pg_stat_user_tables;
```

---

## Notes

- Tous les timestamps sont en UTC
- Les valeurs nutritionnelles sont normalisées (grammes, calories en kcal)
- Les contraintes de validation sont également appliquées au niveau application (Pydantic)
- Les relations sont gérées via SQLAlchemy ORM
