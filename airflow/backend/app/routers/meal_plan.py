from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database.db import get_db
from ..schemas.meal_plan_schema import MealPlanResponse
from ..services import user_service
from ..services.tdee_predictor import predict_tdee
from ..services.nutrition_rules import adjust_tdee_for_goal, calculate_macro_targets
from ..services.rule_based_recommender import generate_daily_meal_plan
from ..dependencies import get_current_user
from typing import Dict, Any

router = APIRouter(
    prefix="/meal_plan",
    tags=["Plan Alimentaire"]
)

@router.post('/generate', response_model=MealPlanResponse)
def generate_meal_plan(
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> MealPlanResponse:
    """
    Génère un plan alimentaire quotidien en orchestrant :
    1. Prédiction TDEE (Modèle ML)
    2. Ajustement et calcul des macros cibles (Règles métier)
    3. Sélection des repas (Filtrage multicritères + Heuristique gloutonne)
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

        # Étape 1: Récupérer TDEE brut (déjà calculé)
        tdee_raw = user_profile_data['predicted_tdee']

        # Étape 2: Ajuster TDEE selon objectif
        goal = user_profile_data.get('goal', 'maintenance')
        tdee_adjusted = adjust_tdee_for_goal(tdee_raw, goal)

        # Étape 3: Calculer les cibles nutritionnelles
        medical_data = user_profile_data.get('medical_data', {})
        macro_targets = calculate_macro_targets(tdee_adjusted, user_profile_data, medical_data)

        # Étape 4: Générer le plan avec le moteur de recommandation
        meal_plan_data = generate_daily_meal_plan(
            db=db,
            user_profile=user_profile_data,
            target_macros=macro_targets,
            calorie_target=tdee_adjusted,
            medical_data=medical_data
        )

        if 'error' in meal_plan_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=meal_plan_data['error']
            )

        # Sauvegarder le plan en base de données
        from ..models.plan import Plan
        db_plan = Plan(
            user_id=current_user_id,
            plan_data=meal_plan_data,
            target_calories=tdee_adjusted,
            target_protein_g=macro_targets['protein_g'],
            target_fat_g=macro_targets['fat_g'],
            target_carbs_g=macro_targets['carbs_g'],
            tdee_adjusted=tdee_adjusted,
            duration='daily'
        )
        db.add(db_plan)
        db.commit()
        db.refresh(db_plan)

        # Construire la réponse
        response = MealPlanResponse(
            target_macros=macro_targets,
            current_macros=meal_plan_data['current_macros'],
            achievement=meal_plan_data['achievement'],
            meals=meal_plan_data['meals'],
            tdee_adjusted=tdee_adjusted
        )

        return response

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"Erreur lors de la génération du plan alimentaire: {e}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la génération du plan: {str(e)}"
        )