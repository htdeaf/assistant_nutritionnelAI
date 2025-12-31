from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database.db import get_db
from ..schemas.tdee_schema import TDEEInput, TDEEOutput
from ..services.tdee_predictor import predict_tdee
from ..services.lifestyle_score import calculate_lifestyle_score
from ..services.nutrition_rules import generate_recommendations
from ..dependencies import get_current_user
from ..models.tdee import TDEERecord

router = APIRouter(
    prefix="/tdee",
    tags=["TDEE & IA"]
)

@router.post('/calc', response_model=TDEEOutput)
def calculate_tdee(
    tdee_input: TDEEInput,
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Calcule la Dépense Énergétique Journalière Totale (TDEE),
    le score de style de vie et les recommandations personnalisées.
    """
    try:
        # Prédiction TDEE
        tdee_value = predict_tdee(tdee_input.model_dump())

        # Calcul du score de style de vie (données médicales vides pour l'instant)
        profile_data = tdee_input.model_dump()
        medical_data = {}  # TODO: récupérer depuis la DB si disponible
        lifestyle_score = calculate_lifestyle_score(profile_data, medical_data)

        # Génération des recommandations
        recommendations = generate_recommendations(profile_data, tdee_value, lifestyle_score)

        # Mettre à jour le profil avec le TDEE calculé
        from ..models.profile import Profile as ProfileModel
        profile = db.query(ProfileModel).filter(ProfileModel.user_id == current_user_id).first()
        if profile:
            profile.predicted_tdee = tdee_value
            # Mettre à jour aussi les autres champs si fournis
            for key, value in tdee_input.model_dump().items():
                if hasattr(profile, key):
                    setattr(profile, key, value)
            db.commit()
        else:
            # Créer un profil si inexistant
            profile = ProfileModel(
                user_id=current_user_id,
                predicted_tdee=tdee_value,
                **tdee_input.model_dump()
            )
            db.add(profile)
            db.commit()

        return TDEEOutput(
            tdee=tdee_value,
            lifestyle_score=lifestyle_score,
            recommendations=recommendations
        )

    except Exception as e:
        import traceback
        print(f"Erreur de calcul TDEE: {e}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur de calcul TDEE: {str(e)}"
        )