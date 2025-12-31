from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from ..models.recipe import Recipe
from ..models.feedback import Feedback
from .nutrition_rules import apply_health_filters
import math
import random

def filter_recipes_by_constraints(
    db: Session,
    user_profile: Dict[str, Any],
    medical_data: Dict[str, Any] = None
) -> List[Recipe]:
    """
    Filtrage initial SQL des recettes selon allergies/contraintes médicales.

    Args:
        db: Session de base de données
        user_profile: Profil utilisateur
        medical_data: Données médicales

    Returns:
        Liste des recettes filtrées
    """
    query = db.query(Recipe)

    # Allergies
    allergies = user_profile.get('allergies', '').lower().split(',')
    if allergies and allergies != ['']:
        # TODO: Implémenter filtrage par ingrédients si nécessaire
        pass

    # Contraintes alimentaires
    restrictions = user_profile.get('dietary_restrictions', '').lower()
    if 'vegan' in restrictions:
        query = query.filter(Recipe.is_vegan == True)
    if 'gluten-free' in restrictions or 'sans gluten' in restrictions:
        query = query.filter(Recipe.is_gluten_free == True)
    if 'halal' in restrictions:
        query = query.filter(Recipe.is_halal == True)

    # Récupérer les recettes
    recipes = query.all()

    # Filtrage médical supplémentaire
    filtered_recipes = []
    for recipe in recipes:
        recipe_dict = {
            'carbs': recipe.carbs,
            'protein': recipe.protein,
            'fat': recipe.fat,
            'calories': recipe.calories
        }

        if medical_data and not apply_health_filters(recipe_dict, user_profile, medical_data):
            continue

        filtered_recipes.append(recipe)

    return filtered_recipes

def get_user_feedback_scores(db: Session, user_id: int, recipe_ids: List[int]) -> Dict[int, float]:
    """
    Récupère les scores de feedback utilisateur pour booster/déclasser les recettes.

    Args:
        db: Session de base de données
        user_id: ID utilisateur
        recipe_ids: Liste des IDs recettes

    Returns:
        Dictionnaire recipe_id -> score_feedback (1.5 pour like, 0.5 pour dislike, 1.0 neutre)
    """
    feedback_scores = {}

    # Récupérer feedback existant
    feedbacks = db.query(Feedback).filter(
        Feedback.user_id == user_id,
        Feedback.recipe_id.in_(recipe_ids)
    ).all()

    for feedback in feedbacks:
        if feedback.feedback_type == 'like':
            feedback_scores[feedback.recipe_id] = 1.5  # Boost
        elif feedback.feedback_type == 'dislike':
            feedback_scores[feedback.recipe_id] = 0.5  # Démote
        elif feedback.feedback_type == 'neutral':
            feedback_scores[feedback.recipe_id] = 1.0  # Neutral

    # Défaut 1.0 pour recettes sans feedback
    for recipe_id in recipe_ids:
        if recipe_id not in feedback_scores:
            feedback_scores[recipe_id] = 1.0

    return feedback_scores

def calculate_macro_gap(current_macros: Dict[str, float], target_macros: Dict[str, float]) -> Dict[str, float]:
    """
    Calcule l'écart entre macros actuelles et cibles.

    Args:
        current_macros: Macros actuelles {'protein_g': float, 'fat_g': float, 'carbs_g': float}
        target_macros: Macros cibles

    Returns:
        Écart positif pour chaque macro
    """
    return {
        'protein_g': max(0, target_macros['protein_g'] - current_macros['protein_g']),
        'fat_g': max(0, target_macros['fat_g'] - current_macros['fat_g']),
        'carbs_g': max(0, target_macros['carbs_g'] - current_macros['carbs_g'])
    }

def score_recipe_for_gap(recipe: Recipe, macro_gap: Dict[str, float], feedback_score: float = 1.0) -> float:
    """
    Score une recette selon sa capacité à combler l'écart macro.

    Args:
        recipe: Objet Recipe
        macro_gap: Écart macro restant
        feedback_score: Score de feedback utilisateur

    Returns:
        Score de priorité (plus élevé = meilleure)
    """
    # Contribution aux macros
    protein_contrib = min(recipe.protein, macro_gap['protein_g'])
    fat_contrib = min(recipe.fat, macro_gap['fat_g'])
    carbs_contrib = min(recipe.carbs, macro_gap['carbs_g'])

    # Score basé sur la contribution pondérée
    # Protéines prioritaires, puis lipides, puis glucides
    score = (protein_contrib * 1.5 + fat_contrib * 1.2 + carbs_contrib * 1.0) * feedback_score

    # Pénalité pour excès calorique (>20% de l'écart total estimé)
    total_gap = sum(macro_gap.values())
    if total_gap > 0 and recipe.calories > total_gap * 4 * 0.2:  # Approximation calories
        score *= 0.8

    return score

def select_meal_with_greedy(
    available_recipes: List[Recipe],
    meal_type: str,
    current_macros: Dict[str, float],
    target_macros: Dict[str, float],
    feedback_scores: Dict[int, float]
) -> Optional[Recipe]:
    """
    Sélectionne la meilleure recette pour un type de repas avec heuristique gloutonne.

    Args:
        available_recipes: Recettes disponibles
        meal_type: Type de repas ('breakfast', 'lunch', 'dinner')
        current_macros: Macros actuelles cumulées
        target_macros: Macros cibles
        feedback_scores: Scores de feedback

    Returns:
        Recette sélectionnée ou None
    """
    # Filtrer par type de repas
    meal_recipes = [r for r in available_recipes if r.meal_type == meal_type]
    if not meal_recipes:
        # Fallback: prendre toutes les recettes si pas de filtrage par type
        meal_recipes = available_recipes

    macro_gap = calculate_macro_gap(current_macros, target_macros)

    best_recipe = None
    best_score = -1

    for recipe in meal_recipes:
        feedback_score = feedback_scores.get(recipe.id, 1.0)
        score = score_recipe_for_gap(recipe, macro_gap, feedback_score)

        if score > best_score:
            best_score = score
            best_recipe = recipe

    return best_recipe

def generate_daily_meal_plan(
    db: Session,
    user_profile: Dict[str, Any],
    target_macros: Dict[str, float],
    calorie_target: float,
    medical_data: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Génère le plan alimentaire quotidien avec heuristique gloutonne.

    Args:
        db: Session de base de données
        user_profile: Profil utilisateur
        target_macros: Macros cibles en grammes
        calorie_target: Cible calorique quotidienne en kcal
        medical_data: Données médicales

    Returns:
        Plan avec repas sélectionnés et macros finales
    """
    user_id = user_profile.get('user_id')

    # Étape 1: Filtrage initial
    filtered_recipes = filter_recipes_by_constraints(db, user_profile, medical_data)
    if not filtered_recipes:
        return {'error': 'Aucune recette ne correspond aux contraintes'}

    # Shuffle pour introduire de la variété
    random.shuffle(filtered_recipes)

    # Récupérer scores de feedback
    recipe_ids = [r.id for r in filtered_recipes]
    feedback_scores = get_user_feedback_scores(db, user_id, recipe_ids) if user_id else {rid: 1.0 for rid in recipe_ids}

    # Initialiser macros cumulées
    current_macros = {'protein_g': 0.0, 'fat_g': 0.0, 'carbs_g': 0.0}
    selected_meals = []
    current_calories = 0.0

    # Types de repas dans l'ordre
    meal_types = ['breakfast', 'lunch', 'dinner', 'snack']

    for meal_type in meal_types:
        # Sélectionner le meilleur repas
        selected_recipe = select_meal_with_greedy(
            filtered_recipes, meal_type, current_macros, target_macros, feedback_scores
        )

        if selected_recipe:
            # Ajouter à la sélection
            meal_data = {
                'meal_type': meal_type,
                'recipe_id': selected_recipe.id,
                'recipe_title': selected_recipe.title,
                'calories': selected_recipe.calories,
                'protein': selected_recipe.protein,
                'fat': selected_recipe.fat,
                'carbs': selected_recipe.carbs,
                'image_url': selected_recipe.image_url
            }
            selected_meals.append(meal_data)

            # Mettre à jour macros cumulées
            current_macros['protein_g'] += selected_recipe.protein
            current_macros['fat_g'] += selected_recipe.fat
            current_macros['carbs_g'] += selected_recipe.carbs

            # Retirer la recette des disponibles
            filtered_recipes.remove(selected_recipe)

    # Calculer pourcentages atteints
    achievement = {
        'protein_pct': min(100, (current_macros['protein_g'] / target_macros['protein_g']) * 100) if target_macros['protein_g'] > 0 else 0,
        'fat_pct': min(100, (current_macros['fat_g'] / target_macros['fat_g']) * 100) if target_macros['fat_g'] > 0 else 0,
        'carbs_pct': min(100, (current_macros['carbs_g'] / target_macros['carbs_g']) * 100) if target_macros['carbs_g'] > 0 else 0
    }

    return {
        'target_macros': target_macros,
        'current_macros': current_macros,
        'achievement': achievement,
        'meals': selected_meals,
        'total_calories': current_calories,
        'calorie_target': calorie_target
    }