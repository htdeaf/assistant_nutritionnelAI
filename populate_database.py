#!/usr/bin/env python3
"""
Script pour peupler la base de données avec des recettes

Ce script exécute directement la logique du pipeline d'importation
pour insérer des données dans la vraie base de données SQLite.
"""

import json
import os
import sys
import psycopg2
from psycopg2.extras import RealDictCursor
from typing import Dict, List

# Ajouter le répertoire backend au path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Importer les utilitaires du pipeline
sys.path.append(os.path.join(os.path.dirname(__file__), 'airflow', 'dags'))
from edamam_utils import parse_recipe

def get_db_connection():
    """Établit une connexion à la base de données PostgreSQL"""
    return psycopg2.connect(
        host="localhost",
        port=1235,
        database="nutrition_db",
        user="postgres",
        password="password"
    )

def create_sample_recipes() -> List[Dict]:
    """Crée des données d'exemple pour simuler l'API Edamam"""
    return [
        {
            "uri": "http://www.edamam.com/ontologies/edamam.owl#recipe_001",
            "label": "Salade de Quinoa Healthy",
            "image": "https://example.com/salad.jpg",
            "source": "Healthy Cookbook",
            "url": "https://example.com/recipe1",
            "yield": 2,
            "dietLabels": ["balanced"],
            "healthLabels": ["vegan", "gluten-free"],
            "cuisineType": ["mediterranean"],
            "mealType": ["lunch"],
            "totalNutrients": {
                "ENERC_KCAL": {"quantity": 450, "unit": "kcal"},
                "FAT": {"quantity": 15, "unit": "g"},
                "CHOCDF": {"quantity": 65, "unit": "g"},
                "PROCNT": {"quantity": 18, "unit": "g"},
                "FIBTG": {"quantity": 12, "unit": "g"},
                "SUGAR": {"quantity": 8, "unit": "g"},
                "NA": {"quantity": 350, "unit": "mg"}
            },
            "ingredients": [
                {"text": "1 cup quinoa", "quantity": 1, "measure": "cup", "food": "quinoa", "weight": 185},
                {"text": "2 tomatoes", "quantity": 2, "measure": "unit", "food": "tomato", "weight": 200},
                {"text": "1 cucumber", "quantity": 1, "measure": "unit", "food": "cucumber", "weight": 150}
            ],
            "instructionLines": ["Rinse quinoa", "Cook quinoa", "Mix with vegetables"]
        },
        {
            "uri": "http://www.edamam.com/ontologies/edamam.owl#recipe_002",
            "label": "Poulet Grillé aux Herbes",
            "image": "https://example.com/chicken.jpg",
            "source": "Fitness Meals",
            "url": "https://example.com/recipe2",
            "yield": 4,
            "dietLabels": ["high-protein"],
            "healthLabels": ["gluten-free"],
            "cuisineType": ["french"],
            "mealType": ["dinner"],
            "totalTime": 30,
            "totalNutrients": {
                "ENERC_KCAL": {"quantity": 320, "unit": "kcal"},
                "FAT": {"quantity": 12, "unit": "g"},
                "CHOCDF": {"quantity": 5, "unit": "g"},
                "PROCNT": {"quantity": 45, "unit": "g"},
                "FIBTG": {"quantity": 2, "unit": "g"},
                "SUGAR": {"quantity": 2, "unit": "g"},
                "NA": {"quantity": 280, "unit": "mg"}
            },
            "ingredients": [
                {"text": "500g chicken breast", "quantity": 500, "measure": "g", "food": "chicken breast", "weight": 500},
                {"text": "2 tbsp olive oil", "quantity": 2, "measure": "tbsp", "food": "olive oil", "weight": 30},
                {"text": "fresh herbs", "quantity": 1, "measure": "unit", "food": "mixed herbs", "weight": 20}
            ],
            "instructionLines": ["Preheat grill", "Season chicken", "Grill chicken"]
        },
        {
            "uri": "http://www.edamam.com/ontologies/edamam.owl#recipe_003",
            "label": "Saumon Grillé avec Légumes",
            "image": "https://example.com/salmon.jpg",
            "source": "Seafood Recipes",
            "url": "https://example.com/recipe3",
            "yield": 2,
            "dietLabels": ["balanced"],
            "healthLabels": ["gluten-free", "dairy-free"],
            "cuisineType": ["american"],
            "mealType": ["dinner"],
            "totalTime": 25,
            "totalNutrients": {
                "ENERC_KCAL": {"quantity": 380, "unit": "kcal"},
                "FAT": {"quantity": 22, "unit": "g"},
                "CHOCDF": {"quantity": 15, "unit": "g"},
                "PROCNT": {"quantity": 32, "unit": "g"},
                "FIBTG": {"quantity": 6, "unit": "g"},
                "SUGAR": {"quantity": 8, "unit": "g"},
                "NA": {"quantity": 320, "unit": "mg"}
            },
            "ingredients": [
                {"text": "200g salmon fillet", "quantity": 200, "measure": "g", "food": "salmon", "weight": 200},
                {"text": "1 zucchini", "quantity": 1, "measure": "unit", "food": "zucchini", "weight": 150},
                {"text": "1 lemon", "quantity": 1, "measure": "unit", "food": "lemon", "weight": 100}
            ],
            "instructionLines": ["Season salmon", "Grill salmon", "Cook vegetables"]
        },
        {
            "uri": "http://www.edamam.com/ontologies/edamam.owl#recipe_004",
            "label": "Omelette aux Légumes",
            "image": "https://example.com/omelette.jpg",
            "source": "Breakfast Recipes",
            "url": "https://example.com/recipe4",
            "yield": 1,
            "dietLabels": ["balanced"],
            "healthLabels": ["gluten-free", "dairy-free"],
            "cuisineType": ["french"],
            "mealType": ["breakfast"],
            "totalTime": 10,
            "totalNutrients": {
                "ENERC_KCAL": {"quantity": 220, "unit": "kcal"},
                "FAT": {"quantity": 14, "unit": "g"},
                "CHOCDF": {"quantity": 8, "unit": "g"},
                "PROCNT": {"quantity": 16, "unit": "g"},
                "FIBTG": {"quantity": 3, "unit": "g"},
                "SUGAR": {"quantity": 4, "unit": "g"},
                "NA": {"quantity": 180, "unit": "mg"}
            },
            "ingredients": [
                {"text": "2 eggs", "quantity": 2, "measure": "unit", "food": "egg", "weight": 100},
                {"text": "1 tomato", "quantity": 1, "measure": "unit", "food": "tomato", "weight": 100},
                {"text": "spinach", "quantity": 50, "measure": "g", "food": "spinach", "weight": 50}
            ],
            "instructionLines": ["Beat eggs", "Add vegetables", "Cook omelette"]
        }
    ]

def populate_database():
    """Peuple la base de données avec des recettes d'exemple"""
    print("DEBUT DU PEUPLEMENT DE LA BASE DE DONNEES")
    print("=" * 60)

    try:
        # Obtenir les données brutes
        print("\n1. Generation des donnees brutes...")
        raw_recipes = create_sample_recipes()
        print(f"   {len(raw_recipes)} recettes generees")

        # Transformer les données
        print("\n2. Transformation des donnees...")
        transformed_recipes = []
        for recipe in raw_recipes:
            transformed = parse_recipe(recipe)
            # Convert to the format expected by the insertion code
            transformed_recipes.append({
                "api_id": transformed["api_id"],
                "title": transformed["title"],
                "calories": transformed["macros"]["calories"],
                "protein_g": transformed["macros"]["protein"],
                "fat_g": transformed["macros"]["fat"],
                "carbs_g": transformed["macros"]["carbs"],
                "fiber_g": transformed["macros"]["fiber"],
                "sugar_g": transformed["macros"]["sugar"],
                "sodium_mg": transformed["macros"]["sodium"],
                "instructions": transformed["instructions"],
                "image_url": transformed["image_url"],
                "is_vegan": transformed["is_vegan"],
                "is_gluten_free": transformed["is_gluten_free"],
                "is_halal": transformed["is_halal"],
                "is_diabetic_friendly": transformed["is_diabetic_friendly"],
                "cuisine_type": transformed["cuisine_type"],
                "meal_type": transformed["meal_type"],
                "ingredients_json": json.dumps(transformed["ingredients"])
            })
        print(f"   {len(transformed_recipes)} recettes transformees")

        # Connexion à la base de données
        print("\n3. Connexion a la base de donnees...")
        conn = get_db_connection()
        cursor = conn.cursor()

        recipes_inserted = 0
        ingredients_processed = 0

        # Insérer chaque recette
        for recipe_data in transformed_recipes:
            try:
                print(f"\n4. Insertion de la recette: {recipe_data['title']}")

                # Insérer la recette
                cursor.execute("""
                    INSERT INTO recipes (
                        api_id, title, calories, protein, fat, carbs, fiber, sugar, sodium,
                        instructions, image_url, is_vegan, is_gluten_free, is_halal,
                        is_diabetic_friendly, cuisine_type, meal_type, created_at, updated_at
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                    ON CONFLICT (api_id) DO UPDATE SET
                        title = EXCLUDED.title,
                        calories = EXCLUDED.calories,
                        protein = EXCLUDED.protein,
                        fat = EXCLUDED.fat,
                        carbs = EXCLUDED.carbs,
                        fiber = EXCLUDED.fiber,
                        sugar = EXCLUDED.sugar,
                        sodium = EXCLUDED.sodium,
                        instructions = EXCLUDED.instructions,
                        image_url = EXCLUDED.image_url,
                        is_vegan = EXCLUDED.is_vegan,
                        is_gluten_free = EXCLUDED.is_gluten_free,
                        is_halal = EXCLUDED.is_halal,
                        is_diabetic_friendly = EXCLUDED.is_diabetic_friendly,
                        cuisine_type = EXCLUDED.cuisine_type,
                        meal_type = EXCLUDED.meal_type,
                        updated_at = CURRENT_TIMESTAMP
                    RETURNING id
                """, (
                    recipe_data["api_id"],
                    recipe_data["title"],
                    recipe_data["calories"],
                    recipe_data["protein_g"],
                    recipe_data["fat_g"],
                    recipe_data["carbs_g"],
                    recipe_data["fiber_g"],
                    recipe_data["sugar_g"],
                    recipe_data["sodium_mg"],
                    recipe_data["instructions"],
                    recipe_data["image_url"],
                    recipe_data["is_vegan"],
                    recipe_data["is_gluten_free"],
                    recipe_data["is_halal"],
                    recipe_data["is_diabetic_friendly"],
                    recipe_data["cuisine_type"],
                    recipe_data["meal_type"]
                ))

                recipe_id = cursor.fetchone()[0]
                recipes_inserted += 1

                # Traiter les ingrédients
                ingredients = json.loads(recipe_data["ingredients_json"])
                for ingredient in ingredients:
                    ingredient_name = ingredient["name"]

                    # Insérer l'ingrédient s'il n'existe pas
                    cursor.execute(
                        "INSERT INTO ingredients (name, created_at) VALUES (%s, CURRENT_TIMESTAMP) ON CONFLICT (name) DO NOTHING",
                        (ingredient_name,)
                    )

                    # Récupérer l'ID de l'ingrédient
                    cursor.execute("SELECT id FROM ingredients WHERE name = %s", (ingredient_name,))
                    ingredient_row = cursor.fetchone()
                    if ingredient_row:
                        ingredient_id = ingredient_row[0]

                        # Créer la relation recette-ingrédient
                        cursor.execute("""
                            INSERT INTO recipe_ingredients
                            (recipe_id, ingredient_id, amount, unit) VALUES (%s, %s, %s, %s)
                            ON CONFLICT (recipe_id, ingredient_id) DO NOTHING
                        """, (recipe_id, ingredient_id, ingredient["amount"], ingredient["unit"]))

                        ingredients_processed += 1

                print(f"   [OK] Recette inseree (ID: {recipe_id})")
                print(f"   [OK] {len(ingredients)} ingredients traites")

            except Exception as e:
                print(f"   [ERROR] Erreur lors de l'insertion: {e}")
                continue

        # Commit des changements
        conn.commit()

        # Vérification finale
        print("\n5. VERIFICATION FINALE")
        print("-" * 30)

        cursor.execute("SELECT COUNT(*) FROM recipes")
        recipe_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM ingredients")
        ingredient_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM recipe_ingredients")
        relation_count = cursor.fetchone()[0]

        print(f"   Recettes en base: {recipe_count}")
        print(f"   Ingredients en base: {ingredient_count}")
        print(f"   Relations en base: {relation_count}")

        conn.close()

        print("\n" + "=" * 60)
        if recipe_count > 0:
            print("SUCCESS - PEUPLEMENT REUSSI !")
            print("   Les tables recipes, ingredients et recipe_ingredients sont maintenant peuplees.")
            print("   Les tests API devraient maintenant fonctionner.")
        else:
            print("FAILED - PEUPLEMENT ECHOUE")
            print("   Aucune donnee n'a ete inseree.")

        return recipe_count > 0

    except Exception as e:
        print(f"\nERROR - ERREUR FATALE: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = populate_database()
    sys.exit(0 if success else 1)