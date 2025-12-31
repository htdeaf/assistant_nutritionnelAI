from pydantic import BaseModel, Field
from typing import Literal, List

# Données d'entrée pour le modèle TDEE
class TDEEInput(BaseModel):
    age: int = Field(..., ge=18, le=100, description="Âge de l'utilisateur en années.")
    gender: Literal['male', 'female'] = Field(..., description="Sexe (homme ou femme).")
    weight: float = Field(..., gt=30, description="Poids de l'utilisateur en kg.")
    height: float = Field(..., gt=100, description="Taille de l'utilisateur en cm.")
    activity_level: Literal['sedentary', 'lightly_active', 'moderate', 'very_active', 'athlete'] = Field(..., description="Niveau d'activité physique.")
    sleep_hours: float = Field(..., ge=0, le=24, description="Heures de sommeil par nuit.")
    water_intake: float = Field(..., ge=0, description="Apport en eau quotidien en litres.")
    stress_level: int = Field(..., ge=1, le=10, description="Niveau de stress (1-10).")
    meals_per_day: int = Field(..., ge=1, le=10, description="Nombre de repas par jour.")
    sugar_intake: float = Field(..., ge=0, description="Apport en sucre quotidien en grammes.")
    fast_food_frequency: int = Field(..., ge=0, description="Fréquence de fast-food par semaine.")
    sport_per_week: int = Field(..., ge=0, description="Nombre de séances de sport par semaine.")
    goal: Literal['loss', 'maintenance', 'gain'] = Field(..., description="Objectif physique.")

# Données de sortie du calcul TDEE
class TDEEOutput(BaseModel):
    tdee: float = Field(..., description="Dépense Énergétique Journalière Totale (calories).")
    lifestyle_score: float = Field(..., description="Score de style de vie (0-10).")
    recommendations: List[str] = Field(..., description="Liste des recommandations personnalisées.")