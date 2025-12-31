from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database.db import get_db
from ..dependencies import get_current_user
from ..models.medical import Medical
from ..schemas.profile_schema import MedicalDataUpdate

router = APIRouter(
    prefix="/medical",
    tags=["Analyses Médicales"]
)

@router.get('/records')
def get_medical_records(
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Récupère toutes les analyses médicales de l'utilisateur connecté."""
    records = db.query(Medical).filter(Medical.user_id == current_user_id).order_by(Medical.date_recorded.desc()).all()
    return records

@router.post('/records')
def create_medical_record(
    medical_data: MedicalDataUpdate,
    current_user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Crée une nouvelle analyse médicale pour l'utilisateur connecté."""
    # Créer un nouvel enregistrement médical
    medical_record = Medical(
        user_id=current_user_id,
        **medical_data.model_dump(exclude_none=True)
    )
    db.add(medical_record)
    db.commit()
    db.refresh(medical_record)
    return medical_record

