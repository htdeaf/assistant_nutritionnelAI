from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
from ..database.db import get_db
from ..services import user_service
from ..services.tdee_predictor import predict_tdee
from ..services.nutrition_rules import adjust_tdee_for_goal, calculate_macro_targets
from ..services.rule_based_recommender import generate_daily_meal_plan
from ..services.gemini_agent import generate_recipe_details
from ..dependencies import get_current_user
from ..models.plan import Plan
from ..models.recipe import Recipe

router = APIRouter(
    prefix="/recommendation",
    tags=["Recommandations"]
)

# Schemas
class GeneratePlanRequest(BaseModel):
    duration: str = "weekly"  # daily, weekly, monthly
    target_calories: Optional[float] = None
    diet_type: Optional[str] = None

class MealInfo(BaseModel):
    meal_type: str
    recipe_id: int
    recipe_title: str
    calories: float
    protein: float
    fat: float
    carbs: float
    ingredients_and_instructions: Optional[str] = None

class DayInfo(BaseModel):
    day: int
    date: str
    meals: List[MealInfo]
    total_calories: float
    total_protein: float
    total_fat: float
    total_carbs: float

class GeneratePlanResponse(BaseModel):
    plan_id: int
    user_id: int
    duration: str
    target_calories: float
    diet_type: Optional[str]
    generated_at: str
    days: List[DayInfo]

@router.post('/generate_plan', response_model=GeneratePlanResponse)
def generate_plan(
    request: GeneratePlanRequest,
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Génère un plan alimentaire personnalisé (quotidien, hebdomadaire ou mensuel).
    """
    try:
        # Récupérer les données complètes du profil utilisateur
        user_profile_data = user_service.get_full_profile_data(db, current_user_id)

        if not user_profile_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profil non trouvé. Veuillez compléter votre profil."
            )

        # Vérifier que le TDEE est disponible
        if not user_profile_data.get('predicted_tdee'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="TDEE non calculé. Veuillez d'abord calculer votre TDEE."
            )

        # Utiliser les calories cibles fournies ou calculer
        target_calories = request.target_calories or user_profile_data['predicted_tdee']

        # Ajuster selon objectif
        goal = user_profile_data.get('goal', 'maintenance')
        tdee_adjusted = adjust_tdee_for_goal(target_calories, goal)

        # Calculer les macros
        medical_data = user_profile_data.get('medical_data', {})
        macro_targets = calculate_macro_targets(tdee_adjusted, user_profile_data, medical_data)

        # Déterminer le nombre de jours
        if request.duration == "daily":
            num_days = 1
        elif request.duration == "weekly":
            num_days = 7
        elif request.duration == "monthly":
            num_days = 30
        else:
            num_days = 7  # default to weekly

        days = []
        total_plan_data = []

        for day in range(1, num_days + 1):
            # Générer le plan pour ce jour
            meal_plan_data = generate_daily_meal_plan(
                db=db,
                user_profile=user_profile_data,
                target_macros=macro_targets,
                medical_data=medical_data
            )

            if 'error' in meal_plan_data:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=meal_plan_data['error']
                )

            # Calculer les totaux pour le jour
            day_date = (datetime.now() + timedelta(days=day-1)).strftime("%Y-%m-%d")

            day_meals = []
            for meal in meal_plan_data['meals']:
                day_meals.append(MealInfo(
                    meal_type=meal['meal_type'],
                    recipe_id=meal['recipe_id'],
                    recipe_title=meal['recipe_title'],
                    calories=meal['calories'],
                    protein=meal['protein'],
                    fat=meal['fat'],
                    carbs=meal['carbs']
                ))

            # Generate ingredients and instructions for each meal
            for meal_info in day_meals:
                recipe = db.query(Recipe).filter(Recipe.id == meal_info.recipe_id).first()
                if recipe:
                    meal_info.ingredients_and_instructions = generate_recipe_details(tdee_adjusted, recipe, db)

            total_calories = sum(meal.calories for meal in day_meals)
            total_protein = sum(meal.protein for meal in day_meals)
            total_fat = sum(meal.fat for meal in day_meals)
            total_carbs = sum(meal.carbs for meal in day_meals)

            days.append(DayInfo(
                day=day,
                date=day_date,
                meals=day_meals,
                total_calories=total_calories,
                total_protein=total_protein,
                total_fat=total_fat,
                total_carbs=total_carbs
            ))

            total_plan_data.append(meal_plan_data)

        # Sauvegarder le plan en base de données
        db_plan = Plan(
            user_id=current_user_id,
            plan_data={"days": [day.dict() for day in days]},
            target_calories=tdee_adjusted,
            target_protein_g=macro_targets['protein_g'],
            target_fat_g=macro_targets['fat_g'],
            target_carbs_g=macro_targets['carbs_g'],
            tdee_adjusted=tdee_adjusted,
            duration=request.duration
        )
        db.add(db_plan)
        db.commit()
        db.refresh(db_plan)

        # Construire la réponse
        response = GeneratePlanResponse(
            plan_id=db_plan.id,
            user_id=current_user_id,
            duration=request.duration,
            target_calories=tdee_adjusted,
            diet_type=request.diet_type,
            generated_at=datetime.now().isoformat(),
            days=days
        )

        return response

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"Erreur lors de la génération du plan: {e}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la génération du plan: {str(e)}"
        )

@router.get('/classify_diet')
def classify_diet(current_user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Classifie le régime optimal pour l'utilisateur.
    """
    # Placeholder - retourner un régime par défaut
    return {
        "diet_type": "mediterranean",
        "confidence": 0.8,
        "reasoning": "Régime méditerranéen recommandé par défaut"
    }

@router.get('/plans')
def get_plans(
    limit: int = 10,
    offset: int = 0,
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Récupère l'historique des plans alimentaires de l'utilisateur.
    """
    plans = db.query(Plan).filter(Plan.user_id == current_user_id).offset(offset).limit(limit).all()

    return [
        {
            "plan_id": plan.id,
            "generated_at": plan.date_generated.isoformat(),
            "duration": plan.duration,
            "target_calories": plan.target_calories
        }
        for plan in plans
    ]