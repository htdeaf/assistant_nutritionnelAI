from typing import Dict, List, Any
from sqlalchemy.orm import Session
from .rule_based_recommender import generate_daily_meal_plan
from .nutrition_rules import adjust_tdee_for_goal, calculate_macro_targets


def generate_comprehensive_plan(
    db: Session,
    user_profile: Dict[str, Any],
    medical_data: Dict[str, Any] = None,
    duration_days: int = 7
) -> Dict[str, Any]:
    """
    Génère un plan nutritionnel complet incluant repas, macros et recommandations.

    Args:
        db: Session de base de données
        user_profile: Profil utilisateur
        medical_data: Données médicales
        duration_days: Durée du plan en jours

    Returns:
        Plan complet
    """
    # Calculer TDEE ajusté
    tdee_base = user_profile.get('predicted_tdee', 2000)
    goal = user_profile.get('goal', 'maintenance')
    tdee_adjusted = adjust_tdee_for_goal(tdee_base, goal)

    # Calculer cibles macro
    macro_targets = calculate_macro_targets(tdee_adjusted, user_profile, medical_data)

    # Générer plan quotidien (pour simplifier, même plan chaque jour)
    daily_plan = generate_daily_meal_plan(
        db=db,
        user_profile=user_profile,
        target_macros=macro_targets,
        calorie_target=tdee_adjusted,
        medical_data=medical_data
    )

    if 'error' in daily_plan:
        return {'error': daily_plan['error']}

    # Répéter pour chaque jour
    days = []
    for day in range(1, duration_days + 1):
        day_data = daily_plan.copy()
        day_data['day'] = day
        days.append(day_data)

    return {
        'tdee_adjusted': tdee_adjusted,
        'macro_targets': macro_targets,
        'duration_days': duration_days,
        'daily_plan': daily_plan,
        'weekly_plan': days
    }


def optimize_plan_for_constraints(
    plan: Dict[str, Any],
    constraints: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Optimise un plan selon des contraintes spécifiques.

    Args:
        plan: Plan de base
        constraints: Contraintes d'optimisation

    Returns:
        Plan optimisé
    """
    # Pour l'instant, retourner le plan tel quel
    # TODO: Implémenter l'optimisation
    return plan