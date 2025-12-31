from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database.db import get_db
from ..dependencies import get_current_user
from ..models.plan import Plan
from ..models.feedback import Feedback
from ..models.recipe import Recipe
from ..schemas.recipe_schema import Recipe as RecipeSchema

router = APIRouter(
    prefix="/history",
    tags=["Historique"]
)

@router.get('/')
def get_user_history(
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 50
):
    """Récupère l'historique des recettes consommées par l'utilisateur."""
    # Récupérer les plans de l'utilisateur
    plans = db.query(Plan).filter(
        Plan.user_id == current_user_id
    ).order_by(Plan.date_generated.desc()).limit(limit).all()
    
    history_items = []
    recipe_ids_seen = set()
    
    for plan in plans:
        plan_data = plan.plan_data if isinstance(plan.plan_data, dict) else {}
        days = plan_data.get('days', [])
        
        for day in days:
            meals = day.get('meals', [])
            for meal in meals:
                recipe_id = meal.get('recipe_id')
                if recipe_id and recipe_id not in recipe_ids_seen:
                    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
                    if recipe:
                        # Récupérer le feedback si existe
                        feedback = db.query(Feedback).filter(
                            Feedback.user_id == current_user_id,
                            Feedback.recipe_id == recipe_id
                        ).first()
                        
                        history_items.append({
                            'id': len(history_items) + 1,
                            'recipe_id': recipe_id,
                            'recipe': recipe,
                            'date_consumed': plan.date_generated.isoformat(),
                            'feedback': {
                                'rating': feedback.rating if feedback else None,
                                'is_liked': feedback.is_liked if feedback else None,
                                'comment': feedback.comment if feedback else None
                            } if feedback else None
                        })
                        recipe_ids_seen.add(recipe_id)
    
    return history_items
