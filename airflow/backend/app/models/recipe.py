from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database.db import Base

class Recipe(Base):
    __tablename__ = 'recipes'
    
    id = Column(Integer, primary_key=True, index=True)
    api_id = Column(String(100), unique=True, index=True, nullable=False)  # ID Edamam (String)
    title = Column(String(255), index=True, nullable=False)
    
    # Macros nutritionnelles (par portion)
    calories = Column(Float, nullable=False)
    protein = Column(Float, nullable=False)
    fat = Column(Float, nullable=False)
    carbs = Column(Float, nullable=False)
    fiber = Column(Float, default=0.0)
    sugar = Column(Float, default=0.0)
    sodium = Column(Float, default=0.0)
    
    # Métadonnées
    instructions = Column(String)  # Instructions de préparation (lien URL)
    image_url = Column(String(500), nullable=True)
    is_vegan = Column(Boolean, default=False)
    is_gluten_free = Column(Boolean, default=False)
    is_halal = Column(Boolean, default=False)
    is_diabetic_friendly = Column(Boolean, default=False)
    cuisine_type = Column(String(100), nullable=True)
    meal_type = Column(String(50), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    recipe_ingredients = relationship("RecipeIngredient", back_populates="recipe")
    feedback = relationship("Feedback", back_populates="recipe")

class RecipeIngredient(Base):
    __tablename__ = 'recipe_ingredients'
    recipe_id = Column(Integer, ForeignKey('recipes.id'), primary_key=True)
    ingredient_id = Column(Integer, ForeignKey('ingredients.id'), primary_key=True)
    amount = Column(Float, nullable=False)
    unit = Column(String(50), nullable=False)
    
    recipe = relationship("Recipe", back_populates="recipe_ingredients")
    ingredient = relationship("Ingredient", back_populates="recipe_ingredients")

# NOTE: Le modèle Ingredient.py doit être créé aussi