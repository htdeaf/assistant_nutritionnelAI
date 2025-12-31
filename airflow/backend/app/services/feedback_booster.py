from typing import Dict, List, Any
from sqlalchemy.orm import Session
from ..models.feedback import Feedback


def boost_recommendations_with_feedback(
    db: Session,
    user_id: int,
    base_recommendations: List[str],
    recipe_ids: List[int] = None
) -> List[str]:
    """
    Améliore les recommandations basées sur l'historique de feedback utilisateur.

    Args:
        db: Session de base de données
        user_id: ID utilisateur
        base_recommendations: Recommandations de base
        recipe_ids: IDs des recettes recommandées (optionnel)

    Returns:
        Recommandations boostées
    """
    boosted = base_recommendations.copy()

    # Récupérer feedback récent
    recent_feedback = db.query(Feedback).filter(
        Feedback.user_id == user_id
    ).order_by(Feedback.date_created.desc()).limit(20).all()

    liked_ingredients = []
    disliked_ingredients = []
    liked_categories = []
    disliked_categories = []

    for fb in recent_feedback:
        if fb.is_liked is True:
            if fb.preferred_ingredients:
                liked_ingredients.extend(fb.preferred_ingredients.split(','))
            if fb.preferred_categories:
                liked_categories.extend(fb.preferred_categories.split(','))
        elif fb.is_liked is False:
            if fb.disliked_ingredients:
                disliked_ingredients.extend(fb.disliked_ingredients.split(','))
            if fb.disliked_categories:
                disliked_categories.extend(fb.disliked_categories.split(','))

    # Ajouter des recommandations basées sur les préférences
    if liked_ingredients:
        unique_liked = list(set(liked_ingredients))
        if len(unique_liked) > 0:
            boosted.append(f"Inclure plus d'ingrédients comme: {', '.join(unique_liked[:3])}")

    if disliked_ingredients:
        unique_disliked = list(set(disliked_ingredients))
        if len(unique_disliked) > 0:
            boosted.append(f"Éviter les ingrédients comme: {', '.join(unique_disliked[:3])}")

    return boosted


def adjust_meal_plan_with_feedback(
    db: Session,
    user_id: int,
    meal_plan: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Ajuste un plan alimentaire basé sur le feedback historique.

    Args:
        db: Session de base de données
        user_id: ID utilisateur
        meal_plan: Plan alimentaire de base

    Returns:
        Plan ajusté
    """
    # Pour l'instant, retourner le plan tel quel
    # TODO: Implémenter l'ajustement basé sur feedback
    return meal_plan