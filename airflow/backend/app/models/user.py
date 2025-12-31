from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database.db import Base

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    profile = relationship("Profile", back_populates="user", uselist=False)
    medical_records = relationship("Medical", back_populates="user")
    meal_plans = relationship("Plan", back_populates="user")
    feedback = relationship("Feedback", back_populates="user")
    tdee_records = relationship("TDEERecord", back_populates="user")