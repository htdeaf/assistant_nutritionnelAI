from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from ..database.db import get_db
from ..models.recipe import Recipe, RecipeIngredient
from ..schemas.recipe_schema import Recipe as RecipeSchema, RecipeListResponse, RecipeIngredientDetail

router = APIRouter(
    prefix="/recipes",
    tags=["Recettes & Data"]
)

@router.get('/', response_model=RecipeListResponse)
def get_recipes(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    query: Optional[str] = None,
    diet: Optional[str] = None,
    health: Optional[str] = None,
    calories_min: Optional[float] = None,
    calories_max: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """
    Récupère une liste paginée de recettes avec filtres optionnels.
    
    Filtres supportés :
    - query : Recherche par nom
    - diet : Type de régime (low-carb, mediterranean, high-protein, keto, vegan, diabetic-friendly)
    - health : Labels santé (gluten-free, halal, vegan)
    - calories_min / calories_max : Plage de calories
    """
    # Requête de base
    db_query = db.query(Recipe)
    
    # Filtres
    if query:
        db_query = db_query.filter(Recipe.title.ilike(f"%{query}%"))
    
    if diet:
        diet_lower = diet.lower()
        if diet_lower == "vegan":
            db_query = db_query.filter(Recipe.is_vegan == True)
        elif diet_lower == "low-carb":
            db_query = db_query.filter(Recipe.carbs < 30)  # Exemple
        elif diet_lower == "high-protein":
            db_query = db_query.filter(Recipe.protein > 20)  # Exemple
        elif diet_lower == "keto":
            db_query = db_query.filter(Recipe.carbs < 20)  # Exemple
        elif diet_lower == "diabetic-friendly":
            db_query = db_query.filter(Recipe.is_diabetic_friendly == True)
    
    if health:
        health_lower = health.lower()
        if health_lower == "gluten-free":
            db_query = db_query.filter(Recipe.is_gluten_free == True)
        elif health_lower == "halal":
            db_query = db_query.filter(Recipe.is_halal == True)
        elif health_lower == "vegan":
            db_query = db_query.filter(Recipe.is_vegan == True)
    
    if calories_min is not None:
        db_query = db_query.filter(Recipe.calories >= calories_min)
    
    if calories_max is not None:
        db_query = db_query.filter(Recipe.calories <= calories_max)
    
    # Compter le total
    total = db_query.count()
    
    # Pagination
    recipes = db_query.offset(skip).limit(limit).all()

    return {
        "total": total,
        "limit": limit,
        "offset": skip,
        "recipes": recipes
    }

@router.get('/{recipe_id}', response_model=RecipeSchema)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    """Récupère les détails d'une recette spécifique avec ingrédients."""
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()

    if recipe is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recette non trouvée"
        )

    # Retourner la recette sans ingrédients (générés par IA)
    return {k: v for k, v in recipe.__dict__.items() if not k.startswith('_')}
