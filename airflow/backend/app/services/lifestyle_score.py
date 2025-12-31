from typing import Dict, Any, List

def calculate_lifestyle_score(profile_data: Dict[str, Any], medical_data: Dict[str, Any]) -> float:
    score = 5.0  # Start at 5/10
    activity_map = {'sedentary': -1, 'lightly_active': 0, 'moderate': 1, 'very_active': 1.5, 'athlete': 2}
    score += activity_map.get(profile_data.get('activity_level', 'sedentary'), 0)

    if profile_data.get('goal') != 'maintenance':
        score += 0.5

    blood_sugar = medical_data.get('blood_sugar')
    if blood_sugar is not None and blood_sugar > 7.0:
        score -= 2

    cholesterol_ldl = medical_data.get('cholesterol_ldl')
    if cholesterol_ldl is not None and cholesterol_ldl > 1.6:
        score -= 1.5

    vitamin_d = medical_data.get('vitamin_d')
    if vitamin_d is not None and vitamin_d < 30:
        score -= 0.5

    if profile_data.get('allergies') or profile_data.get('dietary_restrictions'):
        score += 0.5

    return max(0, min(10, score))


def classify_dietary_needs(score: int, medical_data: Dict[str, Any]) -> List[str]:
    needs = []

    if medical_data.get('blood_sugar') and medical_data['blood_sugar'] > 7.0:
        needs.append("low-carb")
        needs.append("diabetic-friendly")

    if medical_data.get('cholesterol_ldl') and medical_data['cholesterol_ldl'] > 1.6:
        needs.append("low-saturated-fat")

    if score < 40:
        needs.append("high-adherence-required")

    diet_restrictions = medical_data.get('dietary_restrictions', '').lower()
    if 'vegan' in diet_restrictions:
        needs.append("vegan")
    elif 'vegetarian' in diet_restrictions:
        needs.append("vegetarian")

    return list(set(needs))
