from typing import List, Dict, Any
from sqlalchemy.orm import Session
from .rule_based_recommender import filter_recipes_by_constraints, get_user_feedback_scores, score_recipe_for_gap, calculate_macro_gap
from ..models.recipe import Recipe


def select_optimal_recipes(
    db: Session,
    user_profile: Dict[str, Any],
    medical_data: Dict[str, Any],
    current_macros: Dict[str, float],
    target_macros: Dict[str, float],
    num_recipes: int = 5
) -> List[Recipe]:
    """
    Sélectionne les recettes optimales selon le profil utilisateur et les besoins macro.

    Args:
        db: Session de base de données
        user_profile: Profil utilisateur
        medical_data: Données médicales
        current_macros: Macros actuelles cumulées
        target_macros: Macros cibles
        num_recipes: Nombre de recettes à sélectionner

    Returns:
        Liste des recettes sélectionnées
    """
    # Filtrage initial
    filtered_recipes = filter_recipes_by_constraints(db, user_profile, medical_data)

    if not filtered_recipes:
        return []

    # Récupérer scores de feedback
    user_id = user_profile.get('user_id')
    recipe_ids = [r.id for r in filtered_recipes]
    feedback_scores = get_user_feedback_scores(db, user_id, recipe_ids) if user_id else {rid: 1.0 for rid in recipe_ids}

    # Calculer écart macro
    macro_gap = calculate_macro_gap(current_macros, target_macros)

    # Scorer et trier les recettes
    scored_recipes = []
    for recipe in filtered_recipes:
        score = score_recipe_for_gap(recipe, macro_gap, feedback_scores.get(recipe.id, 1.0))
        scored_recipes.append((recipe, score))

    # Trier par score décroissant
    scored_recipes.sort(key=lambda x: x[1], reverse=True)

    # Retourner les meilleures
    return [recipe for recipe, score in scored_recipes[:num_recipes]]


def recommend_recipes_for_meal(
    db: Session,
    user_profile: Dict[str, Any],
    medical_data: Dict[str, Any],
    meal_type: str,
    current_macros: Dict[str, float],
    target_macros: Dict[str, float],
    num_suggestions: int = 3
) -> List[Dict[str, Any]]:
    """
    Recommande des recettes pour un type de repas spécifique.

    Args:
        db: Session de base de données
        user_profile: Profil utilisateur
        medical_data: Données médicales
        meal_type: Type de repas ('breakfast', 'lunch', 'dinner')
        current_macros: Macros actuelles
        target_macros: Macros cibles
        num_suggestions: Nombre de suggestions

    Returns:
        Liste de recettes recommandées avec détails
    """
    selected_recipes = select_optimal_recipes(
        db, user_profile, medical_data, current_macros, target_macros, num_suggestions
    )

    recommendations = []
    for recipe in selected_recipes:
        recommendations.append({
            'id': recipe.id,
            'title': recipe.title,
            'calories': recipe.calories,
            'protein': recipe.protein,
            'fat': recipe.fat,
            'carbs': recipe.carbs,
            'meal_type': recipe.meal_type,
            'image_url': recipe.image_url
        })

    return recommendations