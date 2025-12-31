from typing import Dict, Any
import os
import joblib


def _mifflin_st_jeor(age: float, gender: str, weight_kg: float, height_cm: float) -> float:
    if gender.lower() in ('male', 'm'):
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161
    return bmr


def _normalize_activity(level: str) -> str:
    level = level.lower().strip()
    mapping = {
        'lightly_active': 'light',
        'very_active': 'active',
        'sedentary': 'sedentary',
        'moderate': 'moderate',
        'athlete': 'athlete',
        'light': 'light',
        'active': 'active'
    }
    return mapping.get(level, 'sedentary')


def _activity_factor(level: str) -> float:
    mapping = {
        'sedentary': 1.2,
        'light': 1.375,
        'moderate': 1.55,
        'active': 1.725,
        'athlete': 1.9
    }
    return mapping.get(level, 1.2)


def predict_tdee(input_data: Dict[str, Any]) -> float:
    age = float(input_data.get('age'))
    gender = str(input_data.get('gender'))
    weight = float(input_data.get('weight'))
    height = float(input_data.get('height'))
    activity_norm = _normalize_activity(input_data.get('activity_level'))
    sleep_hours = float(input_data.get('sleep_hours', 8))
    water_intake = float(input_data.get('water_intake', 2))
    stress_level = int(input_data.get('stress_level', 5))
    meals_per_day = int(input_data.get('meals_per_day', 3))
    sugar_intake = float(input_data.get('sugar_intake', 50))
    fast_food_frequency = int(input_data.get('fast_food_frequency', 2))
    sport_per_week = int(input_data.get('sport_per_week', 3))
    goal = str(input_data.get('goal', 'maintenance'))

    # chemin robuste
    base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    model_path = os.path.join(base, "app", "ml_models", "best_model_Ridge.joblib")

    # essayer modèle ML
    if os.path.exists(model_path):
        try:
            model = joblib.load(model_path)
            # Features: age, gender_encoded, weight, height, sleep, water, stress, meals, sugar, fast_food, sport, goal_encoded
            goal_encoded = {'loss': 0, 'maintenance': 1, 'gain': 2}.get(goal, 1)
            features = [age, 0 if gender == "male" else 1, weight, height, sleep_hours, water_intake, stress_level, meals_per_day, sugar_intake, fast_food_frequency, sport_per_week, goal_encoded]
            pred = model.predict([features])
            return float(pred[0])
        except Exception as e:
            print(f"ML prediction failed (using fallback): {e}")
            pass  # fallback

    # fallback formule
    bmr = _mifflin_st_jeor(age, gender, weight, height)
    factor = _activity_factor(activity_norm)
    return round(bmr * factor, 1)
