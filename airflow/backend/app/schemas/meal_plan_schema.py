from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from datetime import datetime

# Schéma pour les macros cibles
class MacroTargets(BaseModel):
    protein_g: float = Field(..., description="Protéines cibles en grammes")
    fat_g: float = Field(..., description="Lipides cibles en grammes")
    carbs_g: float = Field(..., description="Glucides cibles en grammes")

# Schéma pour les macros actuelles
class CurrentMacros(BaseModel):
    protein_g: float = Field(..., description="Protéines actuelles en grammes")
    fat_g: float = Field(..., description="Lipides actuels en grammes")
    carbs_g: float = Field(..., description="Glucides actuels en grammes")

# Schéma pour le pourcentage d'atteinte des objectifs
class Achievement(BaseModel):
    protein_pct: float = Field(..., description="Pourcentage d'atteinte protéines")
    fat_pct: float = Field(..., description="Pourcentage d'atteinte lipides")
    carbs_pct: float = Field(..., description="Pourcentage d'atteinte glucides")

# Schéma pour un repas sélectionné
class SelectedMeal(BaseModel):
    meal_type: str = Field(..., description="Type de repas (breakfast, lunch, dinner, snack)")
    recipe_id: int
    recipe_title: str
    calories: float
    protein: float
    fat: float
    carbs: float
    image_url: Optional[str] = None
    instructions: Optional[str] = None
    is_halal: Optional[bool] = None
    ingredients: List[str] = Field(default_factory=list)

# Schéma de réponse du plan alimentaire
class MealPlanResponse(BaseModel):
    target_macros: MacroTargets
    current_macros: CurrentMacros
    achievement: Achievement
    meals: List[SelectedMeal]
    tdee_adjusted: float = Field(..., description="TDEE ajusté pour l'objectif")

    class Config:
        from_attributes = True