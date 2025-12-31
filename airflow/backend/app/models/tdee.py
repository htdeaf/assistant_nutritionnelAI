from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database.db import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .user import User

class TDEERecord(Base):
    __tablename__ = 'tdee_records'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    tdee_value = Column(Float, nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(20), nullable=False)
    weight = Column(Float, nullable=False)
    height = Column(Float, nullable=False)
    activity_level = Column(String(50), nullable=False)
    
    date_calculated = Column(DateTime, default=datetime.utcnow)
    
    # Relation inverse avec User
    user = relationship("User", back_populates="tdee_records")

