from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database.db import get_db
from ..dependencies import get_current_user
from ..schemas.user_schema import User
from ..services import user_service

router = APIRouter(
    prefix="/users",
    tags=["Utilisateurs"]
)

@router.get('/me', response_model=User)
def get_current_user_info(
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Récupère les informations de l'utilisateur connecté."""
    user = user_service.get_user_by_id(db, current_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Utilisateur non trouvé"
        )
    return user
