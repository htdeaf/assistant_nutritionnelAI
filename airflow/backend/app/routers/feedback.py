from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional
from ..database.db import get_db
from ..dependencies import get_current_user
from ..models.feedback import Feedback

router = APIRouter(
    prefix="/feedback",
    tags=["Feedback"]
)

class FeedbackCreate(BaseModel):
    recipe_id: int = Field(..., description="ID de la recette")
    feedback_type: str = Field(..., pattern="^(like|dislike|neutral)$", description="Type de feedback: like, dislike, neutral")
    comment: Optional[str] = Field(None, description="Commentaire optionnel")

@router.post('/')
def create_feedback(
    feedback_data: FeedbackCreate,
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Crée ou met à jour un feedback pour une recette."""
    # Vérifier si un feedback existe déjà
    existing_feedback = db.query(Feedback).filter(
        Feedback.user_id == current_user_id,
        Feedback.recipe_id == feedback_data.recipe_id
    ).first()
    
    if existing_feedback:
        # Mettre à jour le feedback existant
        existing_feedback.feedback_type = feedback_data.feedback_type
        if feedback_data.comment is not None:
            existing_feedback.comment = feedback_data.comment
    else:
        # Créer un nouveau feedback
        new_feedback = Feedback(
            user_id=current_user_id,
            recipe_id=feedback_data.recipe_id,
            feedback_type=feedback_data.feedback_type,
            comment=feedback_data.comment
        )
        db.add(new_feedback)
    
    db.commit()
    
    return {"message": "Feedback enregistré avec succès"}

