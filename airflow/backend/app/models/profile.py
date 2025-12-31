from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database.db import Base
from typing import TYPE_CHECKING

# Aide à éviter les références circulaires lors de l'exécution
if TYPE_CHECKING:
    from .user import User

class Profile(Base):
    __tablename__ = 'profiles'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), unique=True, nullable=False)
    
    # Données de base
    age = Column(Integer, nullable=False)
    gender = Column(String(20), nullable=False) # 'male', 'female', 'other'
    weight = Column(Float, nullable=False) # kg
    height = Column(Float, nullable=False) # cm
    activity_level = Column(String(50), nullable=False) # 'sedentary', 'moderate', 'athlete'
    goal = Column(String(50), nullable=False) # 'loss', 'maintenance', 'gain'

    # Données lifestyle
    sleep_hours = Column(Float, nullable=True) # heures de sommeil
    water_intake = Column(Float, nullable=True) # litres par jour
    stress_level = Column(Integer, nullable=True) # 1-10
    meals_per_day = Column(Integer, nullable=True) # nombre de repas
    sugar_intake = Column(Float, nullable=True) # grammes par jour
    fast_food_frequency = Column(Integer, nullable=True) # par semaine
    sport_per_week = Column(Integer, nullable=True) # séances par semaine

    # Contraintes alimentaires
    allergies = Column(String, default="")
    dietary_restrictions = Column(String, default="") # 'vegan', 'low-carb', 'halal'

    # Résultat de la prédiction TDEE
    predicted_tdee = Column(Float, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relation inverse avec User
    user = relationship("User", back_populates="profile")