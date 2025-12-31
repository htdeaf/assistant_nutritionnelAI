from airflow.decorators import dag, task
from airflow.models import Variable
from airflow.providers.postgres.hooks.postgres import PostgresHook
from psycopg2.extras import RealDictCursor
from datetime import datetime
import os
import requests
import time
import sys

# Add backend path to sys.path for imports
backend_path = os.path.join(os.path.dirname(__file__), "..", "backend")
sys.path.append(backend_path)
from app.utils.image_utils import download_image

# Définition du DAG
@dag(
    dag_id="recipe_initial_import_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule=None,  # Exécution manuelle pour l'import initial
    catchup=False,
    tags=["data_ingestion", "initial", "edamam"],
)
def recipe_initial_import():

    @task
    def authenticate_edamam():
        """Charge les clés Edamam depuis les Variables Airflow."""
        app_id = Variable.get("EDAMAM_APP_ID")
        app_key = Variable.get("EDAMAM_APP_KEY")
        account_user = Variable.get("Edamam_Account_User", default_var=None)
        if not app_id or not app_key:
            raise ValueError("EDAMAM_APP_ID et EDAMAM_APP_KEY doivent être configurés.")
        return {"app_id": app_id, "app_key": app_key, "account_user": account_user}

    @task
    def search_recipes_edamam(credentials: dict, query: str = "healthy", number: int = 100):
        """Recherche des recettes via Edamam API et télécharge immédiatement les images."""
        url = "https://api.edamam.com/api/recipes/v2"
        params = {
            "type": "public",
            "q": query,
            "app_id": credentials["app_id"],
            "app_key": credentials["app_key"],
            "to": min(number, 100),
            "field": [
                "uri", "label", "image", "url", "ingredientLines", "calories",
                "totalNutrients", "dietLabels", "healthLabels", "cuisineType", "mealType"
            ]
        }

        headers = {}
        if credentials.get("account_user"):
            headers["Edamam-Account-User"] = credentials["account_user"]

        # Path to static images directory (relative path from dags directory)
        static_images_dir = os.path.join(os.path.dirname(__file__), "..", "backend", "static", "images")
        os.makedirs(static_images_dir, exist_ok=True)
        print(f"Répertoire images configuré: {static_images_dir} (existe: {os.path.exists(static_images_dir)})")

        try:
            response = requests.get(url, params=params, headers=headers, timeout=15)
            response.raise_for_status()
            data = response.json()
            recipes = [hit["recipe"] for hit in data.get("hits", [])]
            print(f"Récupéré {len(recipes)} recettes pour '{query}'")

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

            print(f"Images téléchargées: {downloaded_count}/{len(recipes)} (Échecs: {failed_count})")
            print(f"Répertoire images: {static_images_dir}")
            return recipes
        except Exception as e:
            print(f"Erreur API Edamam: {e}")
            return []

    @task
    def extract_nutrition_data(recipes: list):
        """Extrait les données nutritionnelles (images déjà téléchargées dans search_recipes_edamam)."""
        enriched_recipes = []

        for recipe in recipes:
            nutrients = recipe.get("totalNutrients", {})

            api_id = recipe.get("uri", "").split("#recipe_")[-1]
            title = recipe.get("label", "")[:255]

            # Image already downloaded in search task, use the local path
            image_url = recipe.get("image")  # Already local path or None
            if image_url and len(image_url) > 500:
                image_url = image_url[:500]

            cuisine_type = recipe.get("cuisineType", [None])[0][:100] if recipe.get("cuisineType") else None
            meal_type = recipe.get("mealType", [None])[0][:50] if recipe.get("mealType") else None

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
                "ingredient_lines": recipe.get("ingredientLines", []),
                "is_vegan": "vegan" in recipe.get("dietLabels", []),
                "is_gluten_free": "gluten-free" in recipe.get("healthLabels", []),
                "is_halal": "halal" in recipe.get("healthLabels", []),
                "is_diabetic_friendly": "sugar-conscious" in recipe.get("healthLabels", []),
                "cuisine_type": cuisine_type,
                "meal_type": meal_type,
            })
        return enriched_recipes

    @task
    def transform_and_insert_recipes(enriched_recipes: list):
        """Insertion des recettes dans PostgreSQL."""
        if not enriched_recipes:
            return {"inserted": 0, "skipped": 0, "total": 0}

        hook = PostgresHook(postgres_conn_id='nutrition_postgres')
        conn = hook.get_conn()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        inserted_count = 0
        skipped_count = 0

        for recipe in enriched_recipes:
            try:
                cur.execute("SELECT id FROM recipes WHERE api_id = %s", (recipe["api_id"],))
                if cur.fetchone():
                    skipped_count += 1
                    continue

                cur.execute("""
                    INSERT INTO recipes (
                        api_id, title, calories, protein, fat, carbs, fiber, sugar, sodium,
                        instructions, image_url, is_vegan, is_gluten_free, is_halal,
                        is_diabetic_friendly, cuisine_type, meal_type
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (
                    recipe["api_id"], recipe["title"], recipe["calories"], recipe["protein"],
                    recipe["fat"], recipe["carbs"], recipe["fiber"], recipe["sugar"], recipe["sodium"],
                    recipe["instructions"], recipe["image_url"], recipe["is_vegan"], recipe["is_gluten_free"],
                    recipe["is_halal"], recipe["is_diabetic_friendly"], recipe["cuisine_type"], recipe["meal_type"]
                ))
                recipe_id = cur.fetchone()['id']

                # Insertion simplifiée des ingrédients
                for line in recipe.get("ingredient_lines", []):
                    name = line.split(",")[0].strip()
                    if not name:
                        continue
                    cur.execute("SELECT id FROM ingredients WHERE name = %s", (name,))
                    ing = cur.fetchone()
                    if not ing:
                        cur.execute("INSERT INTO ingredients (name) VALUES (%s) RETURNING id", (name,))
                        ingredient_id = cur.fetchone()['id']
                    else:
                        ingredient_id = ing['id']

                    cur.execute("""
                        INSERT INTO recipe_ingredients (recipe_id, ingredient_id, amount, unit)
                        VALUES (%s, %s, %s, %s)
                        ON CONFLICT (recipe_id, ingredient_id) DO NOTHING
                    """, (recipe_id, ingredient_id, 1.0, "unit"))

                conn.commit()
                inserted_count += 1
            except Exception as e:
                print(f"Erreur recette {recipe.get('title')}: {e}")
                conn.rollback()
                skipped_count += 1

        cur.close()
        conn.close()
        return {"inserted": inserted_count, "skipped": skipped_count, "total": len(enriched_recipes)}

    @task
    def summarize_import(results: list):
        total_inserted = sum(r.get("inserted", 0) for r in results)
        total_skipped = sum(r.get("skipped", 0) for r in results)
        print(f"=== RÉSUMÉ IMPORT ===\nTotal inséré: {total_inserted}\nTotal ignoré: {total_skipped}")
        return {"total_inserted": total_inserted, "total_skipped": total_skipped}

    # Orchestration
    credentials = authenticate_edamam()
    queries = ["healthy", "mediterranean", "low-carb", "high-protein", "vegan", "keto"]
    all_results = []
    for query in queries:
        recipes = search_recipes_edamam(credentials, query=query, number=100)
        enriched = extract_nutrition_data(recipes)
        result = transform_and_insert_recipes(enriched)
        all_results.append(result)
        time.sleep(1)  # éviter rate limiting

    summarize_import(all_results)

recipe_initial_import()

