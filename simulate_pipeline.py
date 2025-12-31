#!/usr/bin/env python3
"""
Script de simulation du pipeline d'importation des recettes

Ce script simule l'execution complete du pipeline ETL sans appeler
reellement l'API Edamam, en utilisant des donnees fictives.
"""

import json
import os
import sys
from typing import Dict, List

# Ajouter le repertoire airflow/dags au path pour importer les utilitaires
sys.path.append(os.path.join(os.path.dirname(__file__), 'airflow', 'dags'))

from edamam_utils import transform_recipe_data, parse_recipe

def simulate_api_response() -> List[Dict]:
    """Simule une reponse de l'API Edamam avec des donnees fictives"""
    mock_recipes = [
        {
            "uri": "http://www.edamam.com/ontologies/edamam.owl#recipe_test1",
            "label": "Salade de Quinoa Healthy",
            "image": "https://example.com/salad.jpg",
            "source": "Test Cookbook",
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
            "totalDaily": {},
            "ingredients": [
                {
                    "text": "1 cup quinoa",
                    "quantity": 1,
                    "measure": "cup",
                    "food": "quinoa",
                    "weight": 185
                },
                {
                    "text": "2 tomatoes",
                    "quantity": 2,
                    "measure": "unit",
                    "food": "tomato",
                    "weight": 200
                }
            ],
            "instructionLines": [
                "Rinse the quinoa under cold water.",
                "Cook quinoa in boiling water for 15 minutes."
            ]
        }
    ]
    return mock_recipes

def simulate_database_insertion(transformed_recipes: List[Dict]):
    """Simule l'insertion en base de donnees"""
    print("\nPHASE 3: INSERTION EN BASE DE DONNEES")
    print("=" * 60)

    recipes_inserted = 0
    ingredients_processed = 0

    for i, recipe in enumerate(transformed_recipes, 1):
        print(f"\nRecette {i}: {recipe['title']}")
        print(f"   ID: {recipe['api_id']}")

        ingredients = json.loads(recipe["ingredients_json"])
        for ingredient in ingredients:
            print(f"   - {ingredient['name']} ({ingredient['amount']} {ingredient['unit']})")
            ingredients_processed += 1

        recipes_inserted += 1

    print(f"\nRESULTATS: {recipes_inserted} recettes, {ingredients_processed} ingredients")

def main():
    """Fonction principale de simulation"""
    print("SIMULATION DU PIPELINE D'IMPORTATION DES RECETTES")
    print("=" * 60)

    try:
        # Phase 1: Extraction
        print("\nPHASE 1: EXTRACTION DES DONNEES")
        print("-" * 40)

        print("Chargement des identifiants Edamam...")
        print("Identifiants charges (simulation)")

        print("\nAppel a l'API Edamam...")
        raw_recipes = simulate_api_response()
        print(f"{len(raw_recipes)} recettes recuperees")

        # Phase 2: Transformation
        print("\nPHASE 2: TRANSFORMATION DES DONNEES")
        print("-" * 40)

        print("Transformation des donnees JSON...")
        transformed_recipes = transform_recipe_data(raw_recipes)
        print(f"{len(transformed_recipes)} recettes transformees")

        # Afficher echantillon
        print("\nECHANTILLON DE DONNEES TRANSFORMEES:")
        for i, recipe in enumerate(transformed_recipes[:1], 1):
            print(f"\nRecette {i}: {recipe['title']}")
            print(f"  Calories: {recipe['calories']:.1f}")
            print(f"  Proteines: {recipe['protein_g']:.1f}g")
            print(f"  Ingredients: {len(json.loads(recipe['ingredients_json']))}")

        # Phase 3: Insertion
        simulate_database_insertion(transformed_recipes)

        # Phase 4: Verification
        print("\nPHASE 4: VERIFICATION FINALE")
        print("-" * 40)

        print("Verification du nombre de recettes...")
        print("Commande SQL: SELECT COUNT(*) FROM recipes;")
        print(f"Resultat simule: {len(transformed_recipes)} recettes")

        if len(transformed_recipes) > 0:
            print("\nPIPELINE REUSSI !")
            print("Les tables sont maintenant peuplees")
        else:
            print("\nPIPELINE ECHOUE")

    except Exception as e:
        print(f"\nERREUR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()