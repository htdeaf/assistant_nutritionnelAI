from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from datetime import datetime

# Schéma pour les données d'un seul repas (simplifié)
class MealDetails(BaseModel):
    recipe_id: int
    recipe_title: str
    calories: float

# Schéma pour un jour
class DayPlan(BaseModel):
    breakfast: MealDetails
    lunch: MealDetails
    dinner: MealDetails
    snacks: Optional[List[MealDetails]] = []

# Schéma de création (ce que le service IA retourne avant l'enregistrement)
class PlanCreate(BaseModel):
    plan_data: Dict[str, DayPlan] = Field(..., description="Détails du plan pour chaque jour (lundi, mardi, etc.)")
    target_calories: float

# Schéma pour la lecture depuis la base de données
class Plan(PlanCreate):
    id: int
    user_id: int
    date_generated: datetime
    
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }