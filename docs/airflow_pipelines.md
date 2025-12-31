# 🔄 Pipelines Airflow/Astro

Documentation complète des DAGs Airflow pour l'orchestration des workflows de données de l'Assistant Nutritionnel IA.

## Vue d'ensemble

Les pipelines Airflow/Astro automatisent :
1. **Import initial des recettes** via API Edamam
2. **Mise à jour hebdomadaire** des recettes et audit
3. **Monitoring IA** (dérive, anomalies, alertes)

## Configuration

### Variables Airflow

Les variables suivantes doivent être configurées dans Airflow :

| Variable | Description | Exemple |
|----------|-------------|---------|
| `EDAMAM_APP_ID` | ID de l'application Edamam | `your_app_id` |
| `EDAMAM_APP_KEY` | Clé API Edamam | `your_app_key` |
| `POSTGRES_CONN_ID` | ID de connexion PostgreSQL | `postgres_default` |
| `SLACK_WEBHOOK_URL` | URL webhook Slack (optionnel) | `https://hooks.slack.com/...` |

### Connexions

**PostgreSQL :**
- Connection ID : `postgres_default`
- Connection Type : `Postgres`
- Host : `db` (nom du service Docker)
- Schema : `nutrition_db`
- Login : `user`
- Password : `password`
- Port : `5432`

### Secrets Manager (Production)

En production, utilisez un gestionnaire de secrets (AWS Secrets Manager, HashiCorp Vault) pour stocker les clés API.

---

## DAG 1 : Import Initial des Recettes

### Objectif

Importer les recettes depuis l'API Edamam et les insérer dans la base de données PostgreSQL.

### DAG ID

`recipe_initial_import_pipeline`

### Schedule

`None` (exécution manuelle pour l'import initial)

### Description

Ce DAG effectue :
1. Authentification Edamam (APP_ID, APP_KEY)
2. Recherche de recettes via Recipe Search API
3. Extraction nutritionnelle via Food Database API
4. Transformation et insertion SQL

### Structure du DAG

```
┌─────────────────┐
│  Authenticate   │
└────────┬────────┘
         │
┌────────▼────────┐
│  Search Recipes │
└────────┬────────┘
         │
┌────────▼────────┐
│ Extract Nutrition│
└────────┬────────┘
         │
┌────────▼────────┐
│ Transform Data  │
└────────┬────────┘
         │
┌────────▼────────┐
│  Insert to DB   │
└─────────────────┘
```

### Tâches

#### 1. Authentification

**Task ID :** `authenticate_edamam`

**Description :** Charge les clés API depuis les Variables Airflow.

**Code :**
```python
@task
def authenticate_edamam():
    """Charge les clés Edamam depuis les Variables Airflow."""
    from airflow.models import Variable
    
    app_id = Variable.get("EDAMAM_APP_ID")
    app_key = Variable.get("EDAMAM_APP_KEY")
    
    if not app_id or not app_key:
        raise ValueError("EDAMAM_APP_ID et EDAMAM_APP_KEY doivent être configurés dans Airflow Variables.")
    
    return {"app_id": app_id, "app_key": app_key}
```

#### 2. Recherche Recettes

**Task ID :** `search_recipes_edamam`

**Description :** Recherche des recettes via l'API Edamam Recipe Search.

**Paramètres :**
- `query` : Terme de recherche (ex: "healthy", "mediterranean")
- `diet` : Type de régime (ex: "high-protein", "low-carb")
- `health` : Labels santé (ex: "gluten-free", "halal")
- `calories` : Plage de calories (ex: "100-500")
- `number` : Nombre de résultats (max 100 par requête)

**Code :**
```python
@task
def search_recipes_edamam(credentials: dict, query: str = "healthy", number: int = 100):
    """Recherche des recettes via Edamam Recipe Search API."""
    import requests
    
    url = "https://api.edamam.com/api/recipes/v2"
    params = {
        "type": "public",
        "q": query,
        "app_id": credentials["app_id"],
        "app_key": credentials["app_key"],
        "to": number,
        "field": ["uri", "label", "image", "source", "url", "yield", 
                  "ingredientLines", "calories", "totalNutrients", "dietLabels", 
                  "healthLabels", "cuisineType", "mealType"]
    }
    
    response = requests.get(url, params=params)
    response.raise_for_status()
    
    data = response.json()
    recipes = [hit["recipe"] for hit in data.get("hits", [])]
    
    return recipes
```

#### 3. Extraction Nutritionnelle

**Task ID :** `extract_nutrition_data`

**Description :** Extrait les données nutritionnelles détaillées pour chaque recette.

**Code :**
```python
@task
def extract_nutrition_data(recipes: list):
    """Extrait les données nutritionnelles depuis les recettes Edamam."""
    enriched_recipes = []
    
    for recipe in recipes:
        nutrients = recipe.get("totalNutrients", {})
        
        enriched_recipe = {
            "api_id": recipe["uri"].split("#recipe_")[1] if "uri" in recipe else None,
            "title": recipe.get("label"),
            "calories": recipe.get("calories", 0.0),
            "protein": nutrients.get("PROCNT", {}).get("quantity", 0.0),
            "fat": nutrients.get("FAT", {}).get("quantity", 0.0),
            "carbs": nutrients.get("CHOCDF", {}).get("quantity", 0.0),
            "fiber": nutrients.get("FIBTG", {}).get("quantity", 0.0),
            "sugar": nutrients.get("SUGAR", {}).get("quantity", 0.0),
            "sodium": nutrients.get("NA", {}).get("quantity", 0.0),
            "image_url": recipe.get("image"),
            "instructions": recipe.get("url"),  # Lien vers instructions
            "ingredient_lines": recipe.get("ingredientLines", []),
            "is_vegan": "vegan" in recipe.get("dietLabels", []),
            "is_gluten_free": "gluten-free" in recipe.get("healthLabels", []),
            "is_halal": "halal" in recipe.get("healthLabels", []),
            "is_diabetic_friendly": "sugar-conscious" in recipe.get("healthLabels", []),
            "cuisine_type": recipe.get("cuisineType", [None])[0] if recipe.get("cuisineType") else None,
            "meal_type": recipe.get("mealType", [None])[0] if recipe.get("mealType") else None,
        }
        
        enriched_recipes.append(enriched_recipe)
    
    return enriched_recipes
```

#### 4. Transformation et Insertion SQL

**Task ID :** `transform_and_insert_recipes`

**Description :** Transforme les données et les insère dans PostgreSQL.

**Code :**
```python
@task
def transform_and_insert_recipes(enriched_recipes: list):
    """Transforme et insère les recettes dans PostgreSQL."""
    from airflow.providers.postgres.hooks.postgres import PostgresHook
    import json
    
    pg_hook = PostgresHook(postgres_conn_id="postgres_default")
    conn = pg_hook.get_conn()
    cur = conn.cursor()
    
    inserted_count = 0
    skipped_count = 0
    
    for recipe in enriched_recipes:
        try:
            # Vérifier si la recette existe déjà
            cur.execute("SELECT id FROM recipes WHERE api_id = %s", (recipe["api_id"],))
            existing = cur.fetchone()
            
            if existing:
                skipped_count += 1
                continue
            
            # Insérer la recette
            insert_recipe_sql = """
                INSERT INTO recipes (
                    api_id, title, calories, protein, fat, carbs, fiber, sugar, sodium,
                    instructions, image_url, is_vegan, is_gluten_free, is_halal,
                    is_diabetic_friendly, cuisine_type, meal_type
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id;
            """
            
            cur.execute(insert_recipe_sql, (
                recipe["api_id"],
                recipe["title"],
                recipe["calories"],
                recipe["protein"],
                recipe["fat"],
                recipe["carbs"],
                recipe["fiber"],
                recipe["sugar"],
                recipe["sodium"],
                recipe["instructions"],
                recipe["image_url"],
                recipe["is_vegan"],
                recipe["is_gluten_free"],
                recipe["is_halal"],
                recipe["is_diabetic_friendly"],
                recipe["cuisine_type"],
                recipe["meal_type"]
            ))
            
            recipe_id = cur.fetchone()[0]
            
            # Insérer les ingrédients
            for ingredient_line in recipe.get("ingredient_lines", []):
                # Parser l'ingrédient (simplifié)
                ingredient_name = ingredient_line.split(",")[0].strip()
                
                # Vérifier/créer l'ingrédient
                cur.execute("SELECT id FROM ingredients WHERE name = %s", (ingredient_name,))
                ingredient_row = cur.fetchone()
                
                if not ingredient_row:
                    cur.execute("INSERT INTO ingredients (name) VALUES (%s) RETURNING id", (ingredient_name,))
                    ingredient_id = cur.fetchone()[0]
                else:
                    ingredient_id = ingredient_row[0]
                
                # Lier recette-ingrédient
                cur.execute("""
                    INSERT INTO recipe_ingredients (recipe_id, ingredient_id, amount, unit)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT DO NOTHING;
                """, (recipe_id, ingredient_id, 1.0, "unit"))
            
            inserted_count += 1
            
        except Exception as e:
            print(f"Erreur lors de l'insertion de la recette {recipe.get('title')}: {e}")
            conn.rollback()
            skipped_count += 1
    
    conn.commit()
    cur.close()
    conn.close()
    
    return {
        "inserted": inserted_count,
        "skipped": skipped_count,
        "total": len(enriched_recipes)
    }
```

### Exécution

**Déclenchement manuel :**
1. Ouvrir l'interface Airflow
2. Trouver le DAG `recipe_initial_import_pipeline`
3. Cliquer sur "Trigger DAG"

**Paramètres :**
- `query` : Terme de recherche (défaut: "healthy")
- `number` : Nombre de recettes (défaut: 100)

---

## DAG 2 : Mise à jour hebdomadaire

### Objectif

Mettre à jour les recettes existantes et importer de nouvelles recettes.

### DAG ID

`recipe_weekly_update_pipeline`

### Schedule

`0 2 * * 0` (tous les dimanches à 2h du matin)

### Description

Ce DAG effectue :
1. Recherche de nouvelles recettes
2. Comparaison API ↔ DB
3. Mise à jour des données nutritionnelles
4. Correction des images manquantes
5. Logs dans Astro UI

### Tâches principales

#### 1. Recherche Nouvelles Recettes

**Task ID :** `search_new_recipes`

**Description :** Recherche des recettes récentes ou populaires.

#### 2. Comparaison API ↔ DB

**Task ID :** `compare_api_db`

**Description :** Compare les données API avec la DB pour détecter les différences.

#### 3. Mise à jour Nutritionnelle

**Task ID :** `update_nutrition_data`

**Description :** Met à jour les valeurs nutritionnelles si elles ont changé.

#### 4. Correction Images Manquantes

**Task ID :** `fix_missing_images`

**Description :** Télécharge les images manquantes.

### Code exemple

```python
@dag(
    dag_id="recipe_weekly_update_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule="0 2 * * 0",  # Tous les dimanches à 2h
    catchup=False,
    tags=["data_update", "weekly"],
)
def recipe_weekly_update():
    @task
    def search_new_recipes(credentials: dict):
        """Recherche de nouvelles recettes."""
        # Recherche avec différents termes
        queries = ["healthy", "mediterranean", "low-carb", "vegan"]
        all_recipes = []
        
        for query in queries:
            recipes = search_recipes_edamam(credentials, query=query, number=50)
            all_recipes.extend(recipes)
        
        return all_recipes
    
    @task
    def compare_api_db(new_recipes: list):
        """Compare les recettes API avec la DB."""
        from airflow.providers.postgres.hooks.postgres import PostgresHook
        
        pg_hook = PostgresHook(postgres_conn_id="postgres_default")
        conn = pg_hook.get_conn()
        cur = conn.cursor()
        
        # Récupérer les IDs existants
        cur.execute("SELECT api_id FROM recipes")
        existing_ids = {row[0] for row in cur.fetchall()}
        
        # Filtrer les nouvelles recettes
        new_recipe_ids = []
        update_recipe_ids = []
        
        for recipe in new_recipes:
            api_id = recipe["uri"].split("#recipe_")[1] if "uri" in recipe else None
            if api_id not in existing_ids:
                new_recipe_ids.append(recipe)
            else:
                update_recipe_ids.append(api_id)
        
        return {
            "new": new_recipe_ids,
            "to_update": update_recipe_ids
        }
    
    # Orchestration
    credentials = authenticate_edamam()
    new_recipes = search_new_recipes(credentials)
    comparison = compare_api_db(new_recipes)
    
    # Traiter les nouvelles recettes
    enriched_new = extract_nutrition_data(comparison["new"])
    insert_new = transform_and_insert_recipes(enriched_new)
    
    # Mettre à jour les existantes
    update_existing = update_nutrition_data(comparison["to_update"], credentials)
    
    # Correction images
    fix_images = fix_missing_images(credentials)

recipe_weekly_update()
```

---

## DAG 3 : Monitoring IA

### Objectif

Surveiller la dérive des modèles ML, détecter les anomalies et envoyer des alertes.

### DAG ID

`ml_monitoring_pipeline`

### Schedule

`0 */6 * * *` (toutes les 6 heures)

### Description

Ce DAG effectue :
1. Vérification de la dérive du modèle TDEE
2. Détection d'anomalies dans les calories (via Edamam)
3. Vérification des valeurs manquantes
4. Envoi d'alertes (Slack/Email) si nécessaire

### Tâches principales

#### 1. Vérification Dérive Modèle TDEE

**Task ID :** `check_model_drift`

**Description :** Compare les prédictions récentes avec les valeurs attendues.

**Code :**
```python
@task
def check_model_drift():
    """Vérifie la dérive du modèle TDEE."""
    from airflow.providers.postgres.hooks.postgres import PostgresHook
    import numpy as np
    
    pg_hook = PostgresHook(postgres_conn_id="postgres_default")
    conn = pg_hook.get_conn()
    cur = conn.cursor()
    
    # Récupérer les prédictions récentes (7 derniers jours)
    cur.execute("""
        SELECT tdee_value, age, gender, weight, height, activity_level
        FROM tdee_records
        WHERE date_calculated >= NOW() - INTERVAL '7 days'
    """)
    
    records = cur.fetchall()
    
    if len(records) < 10:
        return {"status": "insufficient_data", "drift_score": None}
    
    # Calculer la dérive (exemple simplifié)
    # En production, utiliser des techniques comme KS test, PSI, etc.
    tdee_values = [r[0] for r in records]
    mean_tdee = np.mean(tdee_values)
    std_tdee = np.std(tdee_values)
    
    # Comparer avec la moyenne historique
    cur.execute("SELECT AVG(tdee_value), STDDEV(tdee_value) FROM tdee_records")
    historical_mean, historical_std = cur.fetchone()
    
    drift_score = abs(mean_tdee - historical_mean) / historical_std if historical_std > 0 else 0
    
    return {
        "status": "ok" if drift_score < 2.0 else "drift_detected",
        "drift_score": drift_score,
        "current_mean": mean_tdee,
        "historical_mean": historical_mean
    }
```

#### 2. Détection Anomalies Calories

**Task ID :** `detect_calorie_anomalies`

**Description :** Détecte les anomalies dans les valeurs de calories des recettes.

**Code :**
```python
@task
def detect_calorie_anomalies():
    """Détecte les anomalies dans les calories des recettes."""
    from airflow.providers.postgres.hooks.postgres import PostgresHook
    import numpy as np
    
    pg_hook = PostgresHook(postgres_conn_id="postgres_default")
    conn = pg_hook.get_conn()
    cur = conn.cursor()
    
    # Récupérer les calories récentes
    cur.execute("""
        SELECT calories FROM recipes
        WHERE updated_at >= NOW() - INTERVAL '7 days'
    """)
    
    calories = [row[0] for row in cur.fetchall()]
    
    if len(calories) < 10:
        return {"status": "insufficient_data", "anomalies": []}
    
    # Détection d'anomalies (IQR method)
    q1 = np.percentile(calories, 25)
    q3 = np.percentile(calories, 75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr
    
    anomalies = [c for c in calories if c < lower_bound or c > upper_bound]
    
    return {
        "status": "ok" if len(anomalies) < len(calories) * 0.05 else "anomalies_detected",
        "anomaly_count": len(anomalies),
        "total_count": len(calories),
        "anomaly_rate": len(anomalies) / len(calories) if calories else 0
    }
```

#### 3. Vérification Valeurs Manquantes

**Task ID :** `check_missing_values`

**Description :** Vérifie les valeurs manquantes dans les tables critiques.

**Code :**
```python
@task
def check_missing_values():
    """Vérifie les valeurs manquantes."""
    from airflow.providers.postgres.hooks.postgres import PostgresHook
    
    pg_hook = PostgresHook(postgres_conn_id="postgres_default")
    conn = pg_hook.get_conn()
    cur = conn.cursor()
    
    checks = {}
    
    # Vérifier images manquantes
    cur.execute("SELECT COUNT(*) FROM recipes WHERE image_url IS NULL")
    missing_images = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM recipes")
    total_recipes = cur.fetchone()[0]
    
    checks["missing_images"] = {
        "count": missing_images,
        "total": total_recipes,
        "rate": missing_images / total_recipes if total_recipes > 0 else 0
    }
    
    # Vérifier instructions manquantes
    cur.execute("SELECT COUNT(*) FROM recipes WHERE instructions IS NULL OR instructions = ''")
    missing_instructions = cur.fetchone()[0]
    
    checks["missing_instructions"] = {
        "count": missing_instructions,
        "total": total_recipes,
        "rate": missing_instructions / total_recipes if total_recipes > 0 else 0
    }
    
    return checks
```

#### 4. Envoi Alertes

**Task ID :** `send_alerts`

**Description :** Envoie des alertes Slack/Email si des problèmes sont détectés.

**Code :**
```python
@task
def send_alerts(drift_result: dict, anomalies_result: dict, missing_values: dict):
    """Envoie des alertes si nécessaire."""
    from airflow.models import Variable
    import requests
    import json
    
    alerts = []
    
    # Vérifier dérive
    if drift_result.get("status") == "drift_detected":
        alerts.append({
            "level": "warning",
            "message": f"Dérive du modèle TDEE détectée. Score: {drift_result.get('drift_score'):.2f}"
        })
    
    # Vérifier anomalies
    if anomalies_result.get("status") == "anomalies_detected":
        anomaly_rate = anomalies_result.get("anomaly_rate", 0)
        if anomaly_rate > 0.20:  # Plus de 20% d'anomalies
            alerts.append({
                "level": "error",
                "message": f"Taux d'anomalies élevé: {anomaly_rate:.2%}"
            })
    
    # Vérifier valeurs manquantes
    if missing_values.get("missing_images", {}).get("rate", 0) > 0.20:
        alerts.append({
            "level": "warning",
            "message": f"Taux d'images manquantes élevé: {missing_values['missing_images']['rate']:.2%}"
        })
    
    # Envoyer alertes Slack
    slack_webhook = Variable.get("SLACK_WEBHOOK_URL", default_var=None)
    if slack_webhook and alerts:
        for alert in alerts:
            payload = {
                "text": f"[{alert['level'].upper()}] {alert['message']}",
                "username": "Airflow Monitoring"
            }
            requests.post(slack_webhook, json=payload)
    
    return {"alerts_sent": len(alerts), "alerts": alerts}
```

### Code complet du DAG

```python
@dag(
    dag_id="ml_monitoring_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule="0 */6 * * *",  # Toutes les 6 heures
    catchup=False,
    tags=["monitoring", "ml"],
)
def ml_monitoring():
    drift_result = check_model_drift()
    anomalies_result = detect_calorie_anomalies()
    missing_values = check_missing_values()
    alerts = send_alerts(drift_result, anomalies_result, missing_values)

ml_monitoring()
```

---

## Logs et Monitoring

### Astro UI

Les logs sont disponibles dans l'interface Astro UI :
- **Logs des tâches** : Cliquer sur une tâche → "Log"
- **Graphique du DAG** : Visualisation des dépendances
- **Historique** : Exécutions passées

### Métriques

- **Taux de succès** : % de DAGs réussis
- **Temps d'exécution** : Durée moyenne des tâches
- **Erreurs** : Nombre d'erreurs par type

---

## Bonnes pratiques

1. **Gestion des erreurs** : Retry automatique avec backoff
2. **Idempotence** : Les tâches peuvent être réexécutées sans effet de bord
3. **Logging** : Logs détaillés pour le debugging
4. **Alertes** : Notifications en cas de problème
5. **Tests** : Tests unitaires pour chaque tâche

---

## Troubleshooting

### Erreur : "EDAMAM_APP_ID not found"

**Solution :** Configurer les variables dans Airflow :
```bash
airflow variables set EDAMAM_APP_ID "your_app_id"
airflow variables set EDAMAM_APP_KEY "your_app_key"
```

### Erreur : "Connection refused" (PostgreSQL)

**Solution :** Vérifier la connexion PostgreSQL dans Airflow Connections.

### Erreur : "Rate limit exceeded" (API Edamam)

**Solution :** Ajouter des délais entre les requêtes ou réduire le nombre de requêtes.

---

## Références

- Airflow Documentation : https://airflow.apache.org/docs/
- Edamam API Documentation : https://developer.edamam.com/
- PostgreSQL Hook : https://airflow.apache.org/docs/apache-airflow-providers-postgres/

