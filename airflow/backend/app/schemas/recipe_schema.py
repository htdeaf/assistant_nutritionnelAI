from pydantic import BaseModel, Field, computed_field
from typing import Optional, List

# --- Schéma Ingrédient ---
class IngredientBase(BaseModel):
    name: str

class IngredientInDB(IngredientBase):
    id: int
    class Config:
        from_attributes = True

# --- Schéma pour l'association Recette-Ingrédient ---
class RecipeIngredientSchema(BaseModel):
    ingredient_name: str
    amount: float
    unit: str

class RecipeIngredientDetail(BaseModel):
    ingredient: IngredientInDB
    amount: float
    unit: str

# --- Schéma Recette ---
class RecipeBase(BaseModel):
    api_id: str  # String pour Edamam
    title: str
    calories: float
    protein: float
    fat: float
    carbs: float
    fiber: Optional[float] = 0.0
    sugar: Optional[float] = 0.0
    sodium: Optional[float] = 0.0
    instructions: Optional[str] = None
    image_url: Optional[str] = None
    is_vegan: bool = False
    is_gluten_free: bool = False
    is_halal: bool = False
    is_diabetic_friendly: bool = False
    cuisine_type: Optional[str] = None
    meal_type: Optional[str] = None

class RecipeCreate(RecipeBase):
    # Liste des ingrédients pour la création
    ingredients: List[RecipeIngredientSchema] = []

class Recipe(RecipeBase):
    id: int

    @computed_field
    @property
    def image_url_full(self) -> Optional[str]:
        """Retourne l'URL complète de l'image."""
        if not self.image_url:
            return None
        if self.image_url.startswith('http') or self.image_url.startswith('/static'):
            return self.image_url  # URL externe ou chemin absolu
        else:
            return f"/static/images/{self.image_url}"  # Chemin relatif local

    class Config:
        from_attributes = True

# Schéma simplifié pour les listes (sans ingrédients pour éviter les problèmes de chargement)
class RecipeListItem(RecipeBase):
    id: int

    @computed_field
    @property
    def image_url_full(self) -> Optional[str]:
        """Retourne l'URL complète de l'image."""
        if not self.image_url:
            return None
        if self.image_url.startswith('http') or self.image_url.startswith('/static'):
            return self.image_url  # URL externe ou chemin absolu
        else:
            return f"/static/images/{self.image_url}"  # Chemin relatif local

    class Config:
        from_attributes = True

# --- Schéma pour liste paginée ---
class RecipeListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    recipes: List[RecipeListItem]
