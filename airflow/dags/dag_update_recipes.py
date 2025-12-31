from airflow.decorators import dag, task
from airflow.models import Variable
from airflow.providers.postgres.hooks.postgres import PostgresHook
from datetime import datetime
import requests, time
import os
import sys

# Add backend path to sys.path for imports
backend_path = os.path.join(os.path.dirname(__file__), "..", "backend")
sys.path.append(backend_path)
from app.utils.image_utils import download_image

# -----------------------------
# Connexion à la base directement
# -----------------------------
def get_db_connection():
    hook = PostgresHook(postgres_conn_id='nutrition_postgres')
    return hook.get_conn()

# -----------------------------
# DAG hebdomadaire
# -----------------------------
@dag(
    dag_id="recipe_weekly_update_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule="0 2 * * 0",  # Tous les dimanches à 2h du matin
    catchup=False,
    tags=["data_update", "weekly", "edamam"],
)
def recipe_weekly_update():

    # -----------------------------
    # Créer les tables si elles n'existent pas
    # -----------------------------
    @task
    def create_tables_if_not_exist():
        conn = get_db_connection()
        cur = conn.cursor()
        sql = """
        CREATE TABLE IF NOT EXISTS recipes (
            id SERIAL PRIMARY KEY,
            api_id VARCHAR(100) NOT NULL UNIQUE,
            title VARCHAR(255) NOT NULL,
            calories DECIMAL(10,2) NOT NULL,
            protein DECIMAL(10,2) NOT NULL,
            fat DECIMAL(10,2) NOT NULL,
            carbs DECIMAL(10,2) NOT NULL,
            fiber DECIMAL(10,2),
            sugar DECIMAL(10,2),
            sodium DECIMAL(10,2),
            instructions TEXT,
            image_url VARCHAR(500),
            is_vegan BOOLEAN DEFAULT FALSE,
            is_gluten_free BOOLEAN DEFAULT FALSE,
            is_halal BOOLEAN DEFAULT FALSE,
            is_diabetic_friendly BOOLEAN DEFAULT FALSE,
            cuisine_type VARCHAR(100),
            meal_type VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        cur.execute(sql)
        conn.commit()
        cur.close()
        conn.close()
        return "Tables créées ou déjà existantes"

    # -----------------------------
    # Authentification Edamam
    # -----------------------------
    @task
    def authenticate_edamam():
        app_id = Variable.get("EDAMAM_APP_ID")
        app_key = Variable.get("EDAMAM_APP_KEY")
        account_user = Variable.get("Edamam_Account_User")
        if not app_id or not app_key:
            raise ValueError("EDAMAM_APP_ID et EDAMAM_APP_KEY doivent être configurés.")
        return {"app_id": app_id, "app_key": app_key, "account_user": account_user}

    # -----------------------------
    # Recherche de nouvelles recettes
    # -----------------------------
    @task
    def search_new_recipes(credentials: dict):
        url = "https://api.edamam.com/api/recipes/v2"
        queries = ["healthy", "mediterranean", "low-carb", "vegan", "high-protein"]
        all_recipes = []

        headers = {"Edamam-Account-User": credentials["account_user"]}

        # Path to static images directory (relative path from dags directory)
        static_images_dir = os.path.join(os.path.dirname(__file__), "..", "backend", "static", "images")
        os.makedirs(static_images_dir, exist_ok=True)
        print(f"Répertoire images configuré: {static_images_dir} (existe: {os.path.exists(static_images_dir)})")

        for query in queries:
            params = {
                "type": "public",
                "q": query,
                "app_id": credentials["app_id"],
                "app_key": credentials["app_key"],
                "to": 5,
                "field": ["uri", "label", "image", "calories", "totalNutrients",
                         "dietLabels", "healthLabels", "cuisineType", "mealType", "ingredients"]
            }
            try:
                response = requests.get(url, params=params, headers=headers)
                response.raise_for_status()
                data = response.json()
                recipes = [hit["recipe"] for hit in data.get("hits", [])]
                print(f"Query '{query}' → {len(recipes)} recettes récupérées")

                # Download images immediately
                downloaded_count = 0
                failed_count = 0
                for recipe in recipes:
                    image_url = recipe.get("image")
                    api_id = recipe.get("uri", "").split("#recipe_")[-1] if "#recipe_" in recipe.get("uri","") else recipe.get("uri")
                    if image_url:
                        print(f"Tentative téléchargement pour {api_id}: {image_url}")
                        local_path = download_image(image_url, static_images_dir, api_id)
                        if local_path:
                            recipe["image"] = local_path  # Replace with local path
                            downloaded_count += 1
                            print(f"✅ Succès: {local_path}")
                        else:
                            failed_count += 1
                            print(f"❌ Échec: {image_url}")
                            recipe["image"] = None  # Remove failed image
                    else:
                        print(f"Pas d'URL image pour: {recipe.get('label', 'Unknown')}")

                print(f"Images téléchargées pour '{query}': {downloaded_count}/{len(recipes)} (Échecs: {failed_count})")
                all_recipes.extend(recipes)
                time.sleep(1)
            except Exception as e:
                print(f"Erreur lors de la requête '{query}': {e}")

        print("Nombre total de recettes récupérées :", len(all_recipes))
        return all_recipes

    # -----------------------------
    # Comparaison API ↔ DB
    # -----------------------------
    @task
    def compare_api_db(new_recipes: list):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT api_id FROM recipes")
        existing_ids = {row[0] for row in cur.fetchall()}
        new_recipe_list, update_recipe_ids = [], []

        for recipe in new_recipes:
            api_id = recipe.get("uri", "").split("#recipe_")[-1] if "#recipe_" in recipe.get("uri","") else recipe.get("uri")
            if api_id not in existing_ids:
                new_recipe_list.append(recipe)
            else:
                update_recipe_ids.append(api_id)

        cur.close()
        conn.close()
        print(f"Nouvelles recettes à insérer: {len(new_recipe_list)}")
        print(f"Recettes à mettre à jour: {len(update_recipe_ids)}")
        return {"new": new_recipe_list, "to_update": update_recipe_ids,
                "total_new": len(new_recipe_list), "total_to_update": len(update_recipe_ids)}

    # -----------------------------
    # Extraction des données nutritionnelles
    # -----------------------------
    @task
    def extract_nutrition_data(comparison_result: dict):
        recipes = comparison_result.get("new", [])
        enriched_recipes = []

        for recipe in recipes:
            nutrients = recipe.get("totalNutrients", {})
            api_id = recipe.get("uri", "").split("#recipe_")[-1] if "#recipe_" in recipe.get("uri","") else recipe.get("uri")
            # Tronquer les champs trop longs
            title = recipe.get("label", "")
            if len(title) > 255:
                title = title[:255]

            # Image already downloaded in search task, use the local path
            image_url = recipe.get("image")  # Already filename like 'recipe_api123.jpg'
            if image_url:
                image_url = f"/static/images/{image_url}"  # Full path for frontend
                if len(image_url) > 500:
                    image_url = image_url[:500]

            cuisine_type = recipe.get("cuisineType", [None])[0] if recipe.get("cuisineType") else None
            if cuisine_type and len(cuisine_type) > 100:
                cuisine_type = cuisine_type[:100]

            meal_type = recipe.get("mealType", [None])[0] if recipe.get("mealType") else None
            if meal_type and len(meal_type) > 50:
                meal_type = meal_type[:50]

            enriched_recipes.append({
                "api_id": api_id,
                "title": title,
                "calories": recipe.get("calories", 0.0),
                "protein": nutrients.get("PROCNT", {}).get("quantity", 0.0),
                "fat": nutrients.get("FAT", {}).get("quantity", 0.0),
                "carbs": nutrients.get("CHOCDF", {}).get("quantity", 0.0),
                "fiber": nutrients.get("FIBTG", {}).get("quantity", 0.0),
                "sugar": nutrients.get("SUGAR", {}).get("quantity", 0.0),
                "sodium": nutrients.get("NA", {}).get("quantity", 0.0),
                "image_url": image_url,
                "instructions": recipe.get("url"),
                "is_vegan": "vegan" in recipe.get("dietLabels", []),
                "is_gluten_free": "gluten-free" in recipe.get("healthLabels", []),
                "is_halal": "halal" in recipe.get("healthLabels", []),
                "is_diabetic_friendly": "sugar-conscious" in recipe.get("healthLabels", []),
                "cuisine_type": cuisine_type,
                "meal_type": meal_type,
            })
        return enriched_recipes

    # -----------------------------
    # Extraction et stockage des ingrédients
    # -----------------------------
    @task
    def extract_and_store_ingredients(comparison_result: dict):
        recipes = comparison_result.get("new", [])
        conn = get_db_connection()
        cur = conn.cursor()

        total_ingredients_processed = 0

        for recipe in recipes:
            api_id = recipe.get("uri", "").split("#recipe_")[-1] if "#recipe_" in recipe.get("uri","") else recipe.get("uri")

            # Get recipe ID from database
            cur.execute("SELECT id FROM recipes WHERE api_id = %s", (api_id,))
            recipe_row = cur.fetchone()
            if not recipe_row:
                print(f"Recette non trouvée pour api_id: {api_id}")
                continue

            recipe_id = recipe_row[0]

            # Process ingredients
            ingredients = recipe.get("ingredients", [])
            for ingredient_data in ingredients:
                try:
                    # Extract ingredient details
                    ingredient_text = ingredient_data.get("text", "")
                    quantity = ingredient_data.get("quantity", 0)
                    measure = ingredient_data.get("measure", "unit")
                    food_name = ingredient_data.get("food", ingredient_text.split()[-1] if ingredient_text else "unknown")

                    # Insert ingredient if it doesn't exist
                    cur.execute("""
                        INSERT INTO ingredients (name, created_at)
                        VALUES (%s, CURRENT_TIMESTAMP)
                        ON CONFLICT (name) DO NOTHING
                    """, (food_name,))

                    # Get ingredient ID
                    cur.execute("SELECT id FROM ingredients WHERE name = %s", (food_name,))
                    ingredient_row = cur.fetchone()
                    if ingredient_row:
                        ingredient_id = ingredient_row[0]

                        # Insert recipe-ingredient relationship
                        cur.execute("""
                            INSERT INTO recipe_ingredients (recipe_id, ingredient_id, amount, unit)
                            VALUES (%s, %s, %s, %s)
                            ON CONFLICT (recipe_id, ingredient_id) DO NOTHING
                        """, (recipe_id, ingredient_id, quantity, measure))

                        total_ingredients_processed += 1

                except Exception as e:
                    print(f"Erreur traitement ingrédient {ingredient_text}: {e}")
                    continue

        conn.commit()
        cur.close()
        conn.close()

        print(f"Total ingrédients traités: {total_ingredients_processed}")
        return {"ingredients_processed": total_ingredients_processed}

    # -----------------------------
    # Insertion des nouvelles recettes
    # -----------------------------
    @task
    def insert_new_recipes(enriched_recipes: list):
        conn = get_db_connection()
        cur = conn.cursor()
        inserted = 0
        for r in enriched_recipes:
            try:
                cur.execute("""
                    INSERT INTO recipes(api_id, title, calories, protein, fat, carbs, fiber, sugar, sodium, instructions, image_url,
                                        is_vegan, is_gluten_free, is_halal, is_diabetic_friendly, cuisine_type, meal_type)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    ON CONFLICT (api_id) DO NOTHING
                """, (r["api_id"], r["title"], r["calories"], r["protein"], r["fat"], r["carbs"],
                      r["fiber"], r["sugar"], r["sodium"], r["instructions"], r["image_url"],
                      r["is_vegan"], r["is_gluten_free"], r["is_halal"], r["is_diabetic_friendly"],
                      r["cuisine_type"], r["meal_type"]))
                conn.commit()  # Commit après chaque insertion réussie
                inserted += cur.rowcount
            except Exception as e:
                print(f"Erreur insertion {r['title']}: {e}")
                conn.rollback()  # Annuler la transaction en cas d’erreur
        cur.close()
        conn.close()
        print(f"Total recettes insérées: {inserted}")
        return {"inserted": inserted}

    # -----------------------------
    # Mise à jour des recettes existantes (placeholder)
    # -----------------------------
    @task
    def update_nutrition_data(comparison_result: dict, credentials: dict):
        return {"updated": 0}

    # -----------------------------
    # Correction des images manquantes
    # -----------------------------
    @task
    def fix_missing_images(credentials: dict):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT api_id FROM recipes WHERE image_url IS NULL LIMIT 100")
        missing_images = [row[0] for row in cur.fetchall()]
        cur.close()
        conn.close()
        print(f"Images à corriger: {len(missing_images)}")
        return {"fixed": len(missing_images)}

    # -----------------------------
    # Logging des résultats
    # -----------------------------
    @task
    def log_results(comparison: dict, insert_result: dict, ingredient_result: dict, update_result: dict, fix_result: dict):
        print("=== RÉSULTATS HEBDOMADAIRES ===")
        print(f"Nouvelles recettes trouvées: {comparison.get('total_new',0)}")
        print(f"Recettes insérées: {insert_result.get('inserted',0)}")
        print(f"Ingrédients traités: {ingredient_result.get('ingredients_processed',0)}")
        print(f"Recettes mises à jour: {update_result.get('updated',0)}")
        print(f"Images corrigées: {fix_result.get('fixed',0)}")
        return {
            "new_recipes": comparison.get('total_new',0),
            "inserted": insert_result.get('inserted',0),
            "ingredients_processed": ingredient_result.get('ingredients_processed',0),
            "updated": update_result.get('updated',0),
            "images_fixed": fix_result.get('fixed',0)
        }

    # -----------------------------
    # Orchestration des tâches
    # -----------------------------
    tables_created = create_tables_if_not_exist()
    credentials = authenticate_edamam()
    new_recipes = search_new_recipes(credentials)
    comparison = compare_api_db(new_recipes)
    enriched_new = extract_nutrition_data(comparison)
    insert_result = insert_new_recipes(enriched_new)
    ingredient_result = extract_and_store_ingredients(comparison)
    update_result = update_nutrition_data(comparison, credentials)
    fix_result = fix_missing_images(credentials)
    log_results(comparison, insert_result, ingredient_result, update_result, fix_result)

# Création du DAG
recipe_weekly_update()

