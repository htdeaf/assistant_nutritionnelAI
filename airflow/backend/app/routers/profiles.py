from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database.db import get_db
from ..dependencies import get_current_user
from ..schemas.profile_schema import Profile, ProfileBase
from ..models.profile import Profile as ProfileModel
from ..services import user_service

router = APIRouter(
    prefix="/profiles",
    tags=["Profils"]
)

@router.get('/me', response_model=Profile)
def get_my_profile(
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Récupère le profil de l'utilisateur connecté."""
    profile = db.query(ProfileModel).filter(ProfileModel.user_id == current_user_id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profil non trouvé. Veuillez compléter votre profil."
        )
    return profile

@router.put('/me', response_model=Profile)
def update_my_profile(
    profile_data: ProfileBase,
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Met à jour le profil de l'utilisateur connecté."""
    profile = db.query(ProfileModel).filter(ProfileModel.user_id == current_user_id).first()
    
    if not profile:
        # Créer le profil s'il n'existe pas
        profile = ProfileModel(
            user_id=current_user_id,
            **profile_data.model_dump()
        )
        db.add(profile)
    else:
        # Mettre à jour le profil existant
        for key, value in profile_data.model_dump().items():
            setattr(profile, key, value)
    
    db.commit()
    db.refresh(profile)
    return profile
