from typing import Dict, Any, List

def adjust_tdee_for_goal(tdee: float, goal: str) -> float:
    """
    Ajuste le TDEE brut en fonction de l'objectif utilisateur.

    Args:
        tdee: TDEE brut calculé par le modèle ML
        goal: Objectif ('loss', 'gain', 'maintenance')

    Returns:
        TDEE ajusté
    """
    if goal == 'loss':
        return tdee * 0.9
    elif goal == 'gain':
        return tdee * 1.1
    else:  # maintenance
        return tdee

def calculate_macro_targets(tdee_adjusted: float, user_profile: Dict[str, Any], medical_data: Dict[str, Any] = None) -> Dict[str, float]:
    """
    Calcule les cibles nutritionnelles finales en grammes basées sur le profil et contraintes.

    Args:
        tdee_adjusted: TDEE ajusté pour l'objectif
        user_profile: Profil utilisateur
        medical_data: Données médicales (optionnel)

    Returns:
        Dictionnaire avec cibles en grammes: {'protein_g': float, 'fat_g': float, 'carbs_g': float}
    """
    # Règles de base pour les pourcentages
    goal = user_profile.get('goal', 'maintenance')
    activity_level = user_profile.get('activity_level', 'moderate')

    # Pourcentages par défaut
    if goal == 'gain':
        protein_pct = 0.25  # 25% protéines pour prise de masse
        fat_pct = 0.25      # 25% lipides
        carbs_pct = 0.50    # 50% glucides
    elif goal == 'loss':
        protein_pct = 0.30  # 30% protéines pour préserver la masse musculaire
        fat_pct = 0.30      # 30% lipides
        carbs_pct = 0.40    # 40% glucides
    else:  # maintenance
        protein_pct = 0.20  # 20% protéines
        fat_pct = 0.30      # 30% lipides
        carbs_pct = 0.50    # 50% glucides

    # Ajustements basés sur l'activité
    if activity_level in ['active', 'athlete']:
        protein_pct += 0.05  # +5% protéines pour sportifs
        carbs_pct += 0.05    # +5% glucides
        fat_pct -= 0.10

    # Ajustements médicaux
    if medical_data:
        # Diabète: réduire glucides
        if medical_data.get('blood_sugar') and medical_data['blood_sugar'] > 7.0:
            carbs_pct = max(0.30, carbs_pct - 0.10)  # Min 30%
            protein_pct += 0.05
            fat_pct += 0.05

        # Cholestérol élevé: ajuster lipides
        if medical_data.get('cholesterol_ldl') and medical_data['cholesterol_ldl'] > 1.6:
            fat_pct = max(0.20, fat_pct - 0.10)  # Min 20%
            carbs_pct += 0.05
            protein_pct += 0.05

    # Normaliser les pourcentages
    total_pct = protein_pct + fat_pct + carbs_pct
    protein_pct /= total_pct
    fat_pct /= total_pct
    carbs_pct /= total_pct

    # Convertir en grammes (1g protéine = 4kcal, 1g lipide = 9kcal, 1g glucide = 4kcal)
    protein_g = (tdee_adjusted * protein_pct) / 4
    fat_g = (tdee_adjusted * fat_pct) / 9
    carbs_g = (tdee_adjusted * carbs_pct) / 4

    return {
        'protein_g': round(protein_g, 1),
        'fat_g': round(fat_g, 1),
        'carbs_g': round(carbs_g, 1)
    }

def apply_health_filters(recipe: Dict[str, Any], user_profile: Dict[str, Any], medical_data: Dict[str, Any]) -> bool:
    """
    Applique des règles de santé strictes à une recette donnée.
    Retourne True si la recette est conforme, False sinon.
    """

    # 1. Règle Diabète (si glycémie > seuil, limiter les glucides)
    if medical_data.get('blood_sugar') and medical_data['blood_sugar'] > 7.0: # Seuil mmol/L
        if recipe['carbs'] > 50: # Grammes de glucides par portion
            return False # Non conforme : trop de glucides

    # 2. Règle Cholestérol (si LDL élevé, limiter les graisses saturées)
    if medical_data.get('cholesterol_ldl') and medical_data['cholesterol_ldl'] > 1.6: # Seuil g/L
        # Supposons que nous ayons 'saturated_fat' dans les données de la recette
        if recipe.get('saturated_fat', 0) > 10:
            return False # Non conforme : trop de graisses saturées

    # 3. Règle Objectif (Ex: boost protéines pour prise de masse ou athlètes)
    if user_profile.get('goal') == 'gain' or user_profile.get('activity_level') == 'athlete':
        # On ne filtre pas, mais on peut donner un score bonus pour le recommandeur
        if recipe['protein'] < 20:
            return True # Conforme, mais moins idéal.

    return True # Conforme à toutes les règles critiques


def generate_recommendations(user_data: Dict[str, Any], tdee: float, lifestyle_score: float) -> List[str]:
    """
    Génère une liste de recommandations basées sur les données utilisateur, TDEE et score de style de vie.

    Args:
        user_data: Données utilisateur (profil + médical)
        tdee: TDEE calculé
        lifestyle_score: Score de style de vie (0-10)

    Returns:
        Liste de recommandations
    """
    recommendations = []

    # Hydration rule
    water_intake = user_data.get('water_intake', 2)
    if water_intake < 2.5:
        recommendations.append("Drink 2.5 L/day")

    # Sleep rule
    sleep_hours = user_data.get('sleep_hours', 8)
    if sleep_hours < 7:
        recommendations.append("Increase sleep to 7-9 hours/night")

    # Activity rule
    activity = user_data.get('activity_level', 'sedentary')
    if activity in ['sedentary', 'lightly_active']:
        recommendations.append("Increase daily activity (walk 30 min)")

    # Sport rule
    sport_per_week = user_data.get('sport_per_week', 0)
    if sport_per_week < 3:
        recommendations.append("Increase cardio 3x/week")

    # Calorie rule
    goal = user_data.get('goal', 'maintenance')
    if goal == 'loss' and tdee > 2000:
        recommendations.append("Reduce calories if higher than TDEE")
    elif goal == 'gain':
        recommendations.append("Increase calories above TDEE for muscle gain")

    # Protein recommendation
    weight = user_data.get('weight', 70)
    protein_min = weight * 1.2  # 1.2g/kg minimum
    recommendations.append(f"1.2 g/kg protein ({protein_min:.1f}g/day)")

    # Sugar adjustment
    sugar_intake = user_data.get('sugar_intake', 50)
    if sugar_intake > 50:
        recommendations.append("Reduce sugar intake to <50g/day")

    # Stress management
    stress_level = user_data.get('stress_level', 5)
    if stress_level > 7:
        recommendations.append("Practice stress management techniques")

    # Final TDEE
    recommendations.append(f"Final TDEE: {tdee:.0f} kcal/day")

    return recommendations