from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database.db import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .user import User
    from .recipe import Recipe

class Feedback(Base):
    __tablename__ = 'feedback'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    recipe_id = Column(Integer, ForeignKey('recipes.id'), nullable=False)

    feedback_type = Column(String(10), nullable=False)  # 'like', 'dislike', 'neutral'
    comment = Column(Text, nullable=True)  # Commentaire optionnel

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relations
    user = relationship("User", back_populates="feedback")
    recipe = relationship("Recipe", back_populates="feedback")

