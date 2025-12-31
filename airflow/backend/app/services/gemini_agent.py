import os
import google.generativeai as genai
from typing import Dict, Any
from sqlalchemy.orm import Session
from ..models.recipe import Recipe
import json

def generate_gemini_recipe_recommendations(tdee: float, db: Session) -> Dict[str, Any]:
    """
    Use Gemini to generate recipe recommendations based on TDEE, with access to the recipe dataset.
    
    Args:
        tdee: The calculated TDEE value
        db: Database session for accessing recipes
        
    Returns:
        Dictionary with recommendations or error
    """
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        return {'error': 'GEMINI_API_KEY environment variable not set'}
    
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    # Fetch recipes from dataset
    recipes = db.query(Recipe).limit(20).all()  # Limit for prompt size
    
    # Build prompt with TDEE and recipe data
    prompt = f"Based on a TDEE of {tdee} calories, recommend a daily meal plan with 4 meals (breakfast, lunch, dinner, snack) from the following recipes. Provide the selected recipes with their ingredients and preparation methods.\n\nRecipes:\n"
    for recipe in recipes:
        prompt += f"- {recipe.title} (Calories: {recipe.calories}, Meal Type: {recipe.meal_type})\n  Ingredients: {recipe.ingredients}\n  Preparation: {recipe.instructions}\n\n"
    
    prompt += "Ensure the total calories are close to the TDEE. Provide the response in a structured format."
    
    try:
        response = model.generate_content(prompt)
        return {
            'tdee': tdee,
            'recommendations': response.text
        }
    except Exception as e:
        return {'error': f'Gemini API error: {str(e)}'}

def generate_recipe_details(tdee: float, recipe: Recipe, db: Session) -> str:
    """
    Use Gemini to generate detailed ingredients and preparation instructions for a specific recipe,
    based on TDEE and inspired by the recipe dataset.

    Args:
        tdee: The calculated TDEE value
        recipe: The Recipe object
        db: Database session for accessing recipes

    Returns:
        Generated text with ingredients and instructions
    """
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        return 'GEMINI_API_KEY environment variable not set'

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash')

    # Fetch some recipes from dataset for inspiration
    recipes = db.query(Recipe).limit(10).all()

    prompt = f"Based on a TDEE of {tdee} calories, generate detailed ingredients and step-by-step preparation instructions for the recipe '{recipe.title}' which has {recipe.calories} calories, {recipe.protein}g protein, {recipe.fat}g fat, {recipe.carbs}g carbs. The recipe is for {recipe.meal_type or 'meal'}, cuisine type {recipe.cuisine_type or 'general'}.\n\nUse the following recipes as inspiration for ingredients and methods:\n"
    for r in recipes:
        prompt += f"- {r.title}: {r.instructions or 'No instructions'}\n"

    prompt += "\nProvide the ingredients list and preparation steps in a combined, coherent text."

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f'Error generating details: {str(e)}'

def complete_recipe(title: str, calories: float, context: str = "Maroc / halal") -> Dict[str, Any]:
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        return {'error': 'GEMINI_API_KEY not set'}

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash')

    prompt = f"Complète la recette '{title}' avec {calories} calories, dans le contexte {context}.\n\nGénère :\n- Liste d'ingrédients réalistes\n- Méthode de préparation détaillée\n- Statut halal (true/false) avec justification\n\nRéponds en JSON avec clés: ingredients (liste de strings), method (string), halal (bool), justification (string)"

    try:
        response = model.generate_content(prompt)
        # Assume response is JSON
        result = json.loads(response.text.strip())
        return result
    except Exception as e:
        return {'error': str(e)}