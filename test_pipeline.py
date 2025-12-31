#!/usr/bin/env python3
"""
Test script for the corrected Airflow pipeline
Tests the SQL files and data insertion logic
"""

import sqlite3
import json
import os
import sys
from typing import Dict, List

# Add airflow/dags to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'airflow', 'dags'))

from edamam_utils import parse_recipe

def get_db_connection():
    """Get database connection"""
    db_path = os.path.join(os.path.dirname(__file__), 'backend', 'nutrition.db')
    return sqlite3.connect(db_path)

def test_sql_files():
    """Test that SQL files are correctly formatted"""
    print("Testing SQL files...")

    insert_sql_path = os.path.join(os.path.dirname(__file__), 'airflow', 'include', 'sql', 'insert_recipe.sql')
    update_sql_path = os.path.join(os.path.dirname(__file__), 'airflow', 'include', 'sql', 'update_recipe.sql')

    # Check insert_recipe.sql
    with open(insert_sql_path, 'r') as f:
        insert_sql = f.read().strip()
    print(f"INSERT SQL: {len(insert_sql)} characters")
    assert 'INSERT OR IGNORE INTO recipes' in insert_sql
    assert 'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)' in insert_sql

    # Check update_recipe.sql
    with open(update_sql_path, 'r') as f:
        update_sql = f.read().strip()
    print(f"UPDATE SQL: {len(update_sql)} characters")
    assert 'UPDATE recipes SET' in update_sql
    assert 'WHERE api_id = ?' in update_sql

    print("OK - SQL files are valid")

def simulate_recipe_data():
    """Create mock Edamam recipe data"""
    return {
        "uri": "http://www.edamam.com/ontologies/edamam.owl#recipe_test123",
        "label": "Test Healthy Salad",
        "image": "https://example.com/test.jpg",
        "source": "Test Source",
        "url": "https://example.com/test",
        "yield": 2,
        "dietLabels": ["balanced"],
        "healthLabels": ["vegan", "gluten-free"],
        "cuisineType": ["mediterranean"],
        "mealType": ["lunch"],
        "totalNutrients": {
            "ENERC_KCAL": {"quantity": 300, "unit": "kcal"},
            "FAT": {"quantity": 10, "unit": "g"},
            "CHOCDF": {"quantity": 40, "unit": "g"},
            "PROCNT": {"quantity": 12, "unit": "g"},
            "FIBTG": {"quantity": 8, "unit": "g"},
            "SUGAR": {"quantity": 6, "unit": "g"},
            "NA": {"quantity": 200, "unit": "mg"}
        },
        "ingredients": [
            {
                "text": "1 cup spinach",
                "quantity": 1,
                "measure": "cup",
                "food": "spinach",
                "weight": 30
            }
        ],
        "instructionLines": ["Mix all ingredients"]
    }

def test_data_transformation():
    """Test recipe data transformation"""
    print("\nTesting data transformation...")

    mock_data = simulate_recipe_data()
    parsed = parse_recipe(mock_data)

    assert parsed['api_id'] == 'test123'
    assert parsed['title'] == 'Test Healthy Salad'
    assert parsed['macros']['calories'] == 150.0  # per serving
    assert parsed['is_vegan'] == True
    assert parsed['is_gluten_free'] == True

    print("OK - Data transformation works")
    return parsed

def test_sql_insertion(parsed_recipe):
    """Test SQL insertion"""
    print("\nTesting SQL insertion...")

    conn = get_db_connection()
    cursor = conn.cursor()

    # Prepare parameters for INSERT
    params = (
        parsed_recipe["api_id"],
        parsed_recipe["title"],
        parsed_recipe["macros"]["calories"],
        parsed_recipe["macros"]["protein"],
        parsed_recipe["macros"]["fat"],
        parsed_recipe["macros"]["carbs"],
        parsed_recipe["macros"]["fiber"],
        parsed_recipe["macros"]["sugar"],
        parsed_recipe["macros"]["sodium"],
        parsed_recipe["instructions"],
        parsed_recipe["image_url"],
        parsed_recipe["is_vegan"],
        parsed_recipe["is_gluten_free"],
        parsed_recipe["is_halal"],
        parsed_recipe["is_diabetic_friendly"],
        parsed_recipe["cuisine_type"],
        parsed_recipe["meal_type"],
    )

    # Read and execute INSERT SQL
    insert_sql_path = os.path.join(os.path.dirname(__file__), 'airflow', 'include', 'sql', 'insert_recipe.sql')
    with open(insert_sql_path, 'r') as f:
        insert_sql = f.read().strip()

    cursor.execute(insert_sql, params)
    conn.commit()

    # Verify insertion
    cursor.execute("SELECT * FROM recipes WHERE api_id = ?", (parsed_recipe["api_id"],))
    row = cursor.fetchone()

    assert row is not None
    assert row[1] == parsed_recipe["api_id"]  # api_id column
    assert row[2] == parsed_recipe["title"]  # title column

    print("OK - SQL insertion works")

    # Clean up
    cursor.execute("DELETE FROM recipes WHERE api_id = ?", (parsed_recipe["api_id"],))
    conn.commit()
    cursor.close()
    conn.close()

def test_sql_update():
    """Test SQL update"""
    print("\nTesting SQL update...")

    conn = get_db_connection()
    cursor = conn.cursor()

    # First insert a test record
    cursor.execute("""
        INSERT INTO recipes (api_id, title, calories, protein, fat, carbs, fiber, sugar, sodium)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, ('update_test', 'Update Test', 100, 5, 3, 10, 2, 1, 50))
    conn.commit()

    # Prepare update parameters
    update_params = (200, 10, 6, 20, 4, 2, 100, 'update_test')  # new values + api_id

    # Read and execute UPDATE SQL
    update_sql_path = os.path.join(os.path.dirname(__file__), 'airflow', 'include', 'sql', 'update_recipe.sql')
    with open(update_sql_path, 'r') as f:
        update_sql = f.read().strip()

    cursor.execute(update_sql, update_params)
    conn.commit()

    # Verify update
    cursor.execute("SELECT calories, protein FROM recipes WHERE api_id = ?", ('update_test',))
    row = cursor.fetchone()

    assert row[0] == 200  # calories
    assert row[1] == 10   # protein

    print("OK - SQL update works")

    # Clean up
    cursor.execute("DELETE FROM recipes WHERE api_id = ?", ('update_test',))
    conn.commit()
    cursor.close()
    conn.close()

def main():
    """Main test function"""
    print("TESTING CORRECTED AIRFLOW PIPELINE")
    print("=" * 50)

    try:
        test_sql_files()
        parsed_recipe = test_data_transformation()
        test_sql_insertion(parsed_recipe)
        test_sql_update()

        print("\n" + "=" * 50)
        print("SUCCESS - ALL TESTS PASSED!")
        print("The pipeline is correctly implemented.")

    except Exception as e:
        print(f"\nERROR - TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()