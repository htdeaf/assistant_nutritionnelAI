from pydantic import BaseModel, Field
from typing import Optional, Literal

# Schéma de base pour la création ou la mise à jour du profil
class ProfileBase(BaseModel):
    age: int = Field(..., ge=18, le=100)
    gender: Literal['male', 'female', 'other']
    weight: float = Field(..., gt=30) # kg
    height: float = Field(..., gt=100) # cm
    activity_level: Literal['sedentary', 'lightly_active', 'moderate', 'very_active', 'athlete']
    goal: Literal['loss', 'maintenance', 'gain']
    allergies: Optional[str] = None
    dietary_restrictions: Optional[str] = None
    
# Schéma pour la réponse (inclut l'ID et le TDEE)
class Profile(ProfileBase):
    id: int
    user_id: int
    predicted_tdee: Optional[float] = None
    
    class Config:
        from_attributes = True

# Schéma pour la mise à jour des données médicales
class MedicalDataUpdate(BaseModel):
    blood_sugar: Optional[float] = None
    cholesterol_ldl: Optional[float] = None
    cholesterol_hdl: Optional[float] = None
    vitamin_d: Optional[float] = None
    blood_pressure_systolic: Optional[int] = None
    blood_pressure_diastolic: Optional[int] = None
    triglycerides: Optional[float] = None