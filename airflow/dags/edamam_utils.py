from __future__ import annotations

import os
from typing import Dict, List, Sequence

from airflow.exceptions import AirflowFailException
from airflow.sdk import Variable   # ✅ CORRECTION ICI

EDAMAM_SEARCH_ENDPOINT = "https://api.edamam.com/api/recipes/v2"
EDAMAM_DETAIL_ENDPOINT = "https://api.edamam.com/api/recipes/v2/{recipe_id}"
DEFAULT_SEARCH_MATRIX: Sequence[Dict[str, str]] = (
    {"q": "healthy", "diet": "balanced", "cuisineType": "mediterranean", "calories": "300-600"},
    {"q": "sport", "diet": "high-protein", "cuisineType": "american", "calories": "400-800"},
    {"q": "detox", "diet": "low-fat", "cuisineType": "asian", "calories": "250-500"},
    {"q": "comfort", "diet": "balanced", "cuisineType": "french", "calories": "350-700"},
)
MICRO_KEYS = {
    "CA": "calcium_mg",
    "FE": "iron_mg",
    "K": "potassium_mg",
    "MG": "magnesium_mg",
    "NA": "sodium_mg",
    "VITC": "vitamin_c_mg",
    "VITD": "vitamin_d_iu",
    "VITB12": "vitamin_b12_mcg",
}
UNIT_MAPPING = {
    "grams": "g",
    "gram": "g",
    "g": "g",
    "kilograms": "kg",
    "kg": "kg",
    "milligrams": "mg",
    "mg": "mg",
    "milliliters": "ml",
    "ml": "ml",
    "liter": "l",
    "liters": "l",
    "cup": "cup",
    "cups": "cup",
    "teaspoon": "tsp",
    "teaspoons": "tsp",
    "tablespoon": "tbsp",
    "tablespoons": "tbsp",
    "ounce": "oz",
    "ounces": "oz",
    "pound": "lb",
    "pounds": "lb",
    "serving": "serving",
    "servings": "serving",
}

def load_edamam_credentials() -> Dict[str, str]:
    app_id = Variable.get("EDAMAM_APP_ID", default_var=None)
    app_key = Variable.get("EDAMAM_APP_KEY", default_var=None)
    if not app_id:
        app_id = (
            os.getenv("EDAMAM_APP_ID")
            or os.getenv("AIRFLOW_VAR_EDAMAM_APP_ID")
            or os.getenv("ASTRO_EDAMAM_APP_ID")
        )
    if not app_key:
        app_key = (
            os.getenv("EDAMAM_APP_KEY")
            or os.getenv("AIRFLOW_VAR_EDAMAM_APP_KEY")
            or os.getenv("ASTRO_EDAMAM_APP_KEY")
        )
    if not app_id or not app_key:
        raise AirflowFailException(
            "Impossible de charger les identifiants Edamam (EDAMAM_APP_ID / EDAMAM_APP_KEY)."
        )
    return {"app_id": app_id, "app_key": app_key}

def extract_recipe_id(uri: str | None) -> str:
    if not uri:
        raise AirflowFailException("Recette sans URI Edamam, impossible d'extraire l'identifiant.")
    return uri.split("#recipe_")[-1]

def _per_serving(value: float, servings: float) -> float:
    return float(value) / servings if servings else float(value)

def _extract_macros(nutrients: Dict[str, Dict[str, float]], servings: float) -> Dict[str, float]:
    return {
        "calories": _per_serving(nutrients.get("ENERC_KCAL", {}).get("quantity", 0.0), servings),
        "fat": _per_serving(nutrients.get("FAT", {}).get("quantity", 0.0), servings),
        "carbs": _per_serving(nutrients.get("CHOCDF", {}).get("quantity", 0.0), servings),
        "protein": _per_serving(nutrients.get("PROCNT", {}).get("quantity", 0.0), servings),
        "fiber": _per_serving(nutrients.get("FIBTG", {}).get("quantity", 0.0), servings),
        "sugar": _per_serving(nutrients.get("SUGAR", {}).get("quantity", 0.0), servings),
        "sodium": _per_serving(nutrients.get("NA", {}).get("quantity", 0.0), servings),
    }

def _extract_micros(nutrients: Dict[str, Dict[str, float]], servings: float) -> Dict[str, float]:
    micros = {}
    for key, alias in MICRO_KEYS.items():
        micros[alias] = _per_serving(nutrients.get(key, {}).get("quantity", 0.0), servings)
    return micros

def _normalize_unit(unit: str | None) -> str:
    if not unit:
        return "unit"
    unit_normalized = unit.strip().lower()
    return UNIT_MAPPING.get(unit_normalized, unit_normalized or "unit")

def _normalize_name(name: str | None) -> str:
    return (name or "").strip().lower()

def parse_recipe(recipe: Dict[str, Dict]) -> Dict[str, Dict]:
    servings = recipe.get("yield") or 1
    nutrients = recipe.get("totalNutrients", {}) or {}
    instruction_lines = recipe.get("instructionLines") or []
    instructions = "\n".join(line.strip() for line in instruction_lines if line) or recipe.get("url", "")
    health_labels = {label.lower() for label in recipe.get("healthLabels", [])}
    diet_labels = {label.lower() for label in recipe.get("dietLabels", [])}
    ingredients = []
    for ingredient in recipe.get("ingredients", []):
        raw_name = ingredient.get("food") or ingredient.get("text")
        if not raw_name:
            continue
        ingredients.append(
            {
                "name": _normalize_name(raw_name),
                "amount": float(ingredient.get("quantity") or 1.0),
                "unit": _normalize_unit(ingredient.get("measure")),
            }
        )

    return {
        "api_id": extract_recipe_id(recipe.get("uri")),
        "title": recipe.get("label", "Sans titre"),
        "instructions": instructions,
        "instruction_lines": instruction_lines,
        "image_url": recipe.get("image"),
        "cuisine_type": recipe.get("cuisineType", [None])[0] if recipe.get("cuisineType") else None,
        "meal_type": recipe.get("mealType", [None])[0] if recipe.get("mealType") else None,
        "is_vegan": "vegan" in diet_labels or "vegan" in health_labels,
        "is_gluten_free": "gluten-free" in health_labels,
        "is_halal": "halal" in health_labels,
        "is_diabetic_friendly": "sugar-conscious" in health_labels or "diabetic-friendly" in health_labels,
        "macros": _extract_macros(nutrients, servings),
        "micros": _extract_micros(nutrients, servings),
        "ingredients": ingredients,
        "duration_minutes": recipe.get("totalTime"),
    }

def detect_optional_columns(cursor) -> Dict[str, bool]:
    cursor.execute("PRAGMA table_info(recipes)")
    columns = {row[1] for row in cursor.fetchall()}
    return {
        "micros": "micronutrients_json" in columns,
        "duration": "preparation_time" in columns,
    }
