from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Date, JSON
from ..config import settings
try:
    # Prefer JSONB for Postgres, but detect runtime DB and fall back to JSON for SQLite
    from sqlalchemy.dialects.postgresql import JSONB as PG_JSONB
except Exception:
    PG_JSONB = None
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database.db import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .user import User

class Plan(Base):
    __tablename__ = 'meal_plans'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Stocker le plan sous forme JSON / JSONB selon l'URL de la base configurée
    if settings.DATABASE_URL and settings.DATABASE_URL.startswith('sqlite'):
        _json_type = JSON
    else:
        # if using Postgres-like URL, prefer JSONB if available
        _json_type = PG_JSONB if PG_JSONB is not None else JSON

    plan_data = Column(_json_type, nullable=False)
    target_calories = Column(Float, nullable=False)
    target_protein_g = Column(Float, nullable=True)  # Cibles en grammes
    target_fat_g = Column(Float, nullable=True)
    target_carbs_g = Column(Float, nullable=True)
    tdee_adjusted = Column(Float, nullable=True)  # TDEE ajusté pour l'objectif
    duration = Column(String(20), nullable=False, default='daily')  # 'daily', 'weekly', 'monthly'
    
    date_generated = Column(DateTime, default=datetime.utcnow)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    
    # Relation inverse avec User
    user = relationship("User", back_populates="meal_plans")