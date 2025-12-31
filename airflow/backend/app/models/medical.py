from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database.db import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .user import User

class Medical(Base):
    __tablename__ = 'medical_records'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Champs pour les analyses médicales
    blood_sugar = Column(Float, nullable=True) # Glycémie (mg/dL)
    cholesterol_ldl = Column(Float, nullable=True) # LDL (mg/dL)
    cholesterol_hdl = Column(Float, nullable=True) # HDL (mg/dL)
    vitamin_d = Column(Float, nullable=True) # Vitamine D (ng/mL)
    blood_pressure_systolic = Column(Integer, nullable=True) # Tension systolique (mmHg)
    blood_pressure_diastolic = Column(Integer, nullable=True) # Tension diastolique (mmHg)
    triglycerides = Column(Float, nullable=True) # Triglycérides (mg/dL)
    
    date_recorded = Column(DateTime, default=datetime.utcnow)

    # Relation inverse avec User
    user = relationship("User", back_populates="medical_records")