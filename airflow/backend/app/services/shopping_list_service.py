from typing import Dict, Any, List
from collections import defaultdict
from sqlalchemy.orm import Session
from ..models.recipe import Recipe, RecipeIngredient
from ..models.ingredient import Ingredient

def generate_shopping_list(plan_data: Dict[str, Any], db: Session = None) -> Dict[str, Any]:
    """
    Génère une liste de courses agrégée à partir d'un plan alimentaire.
    
    Args:
        plan_data: Données du plan alimentaire (format du service recommender)
        db: Session de base de données (optionnel)
    
    Returns:
        Dictionnaire avec les ingrédients groupés par catégorie
    """
    ingredients_map = defaultdict(lambda: {'quantity': 0, 'unit': '', 'category': 'Autres', 'recipes': []})
    
    # Parcourir tous les jours du plan
    days = plan_data.get('days', [])
    recipe_ids = set()
    
    for day in days:
        meals = day.get('meals', [])
        for meal in meals:
            recipe_id = meal.get('recipe_id')
            if recipe_id:
                recipe_ids.add(recipe_id)
    
    # Récupérer les ingrédients depuis la DB si disponible
    if db and recipe_ids:
        recipes = db.query(Recipe).filter(Recipe.id.in_(recipe_ids)).all()
        
        for recipe in recipes:
            # Récupérer les ingrédients de la recette
            recipe_ingredients = db.query(RecipeIngredient).filter(
                RecipeIngredient.recipe_id == recipe.id
            ).all()
            
            for ri in recipe_ingredients:
                ingredient = db.query(Ingredient).filter(Ingredient.id == ri.ingredient_id).first()
                if ingredient:
                    ingredient_name = ingredient.name.lower()
                    if ingredient_name not in ingredients_map:
                        ingredients_map[ingredient_name] = {
                            'quantity': 0,
                            'unit': ri.unit,
                            'category': ingredient.category or 'Autres',
                            'recipes': []
                        }
                    
                    ingredients_map[ingredient_name]['quantity'] += ri.amount
                    if recipe.title not in ingredients_map[ingredient_name]['recipes']:
                        ingredients_map[ingredient_name]['recipes'].append(recipe.title)
    
    # Si pas de DB ou pas d'ingrédients, créer une liste basique
    if not ingredients_map:
        # Liste générique basée sur les recettes
        for day in days:
            meals = day.get('meals', [])
            for meal in meals:
                recipe_title = meal.get('recipe_title', 'Recette')
                # Ajouter des ingrédients génériques
                generic_ingredients = ['Huile d\'olive', 'Sel', 'Poivre', 'Ail']
                for ing in generic_ingredients:
                    ing_lower = ing.lower()
                    if ing_lower not in ingredients_map:
                        ingredients_map[ing_lower] = {
                            'quantity': 1,
                            'unit': 'unité',
                            'category': 'Épicerie',
                            'recipes': []
                        }
                    if recipe_title not in ingredients_map[ing_lower]['recipes']:
                        ingredients_map[ing_lower]['recipes'].append(recipe_title)
    
    # Convertir en liste
    items = []
    for name, data in ingredients_map.items():
        items.append({
            'name': name.capitalize(),
            'quantity': round(data['quantity'], 2),
            'unit': data['unit'],
            'category': data['category'],
            'price': None,  # À calculer si on a des données de prix
            'recipes': data['recipes'][:3]  # Limiter à 3 recettes
        })
    
    # Trier par catégorie puis par nom
    items.sort(key=lambda x: (x['category'], x['name']))
    
    # Grouper par catégorie
    total_cost = sum(item.get('price', 0) or 0 for item in items)
    
    return {
        'items': items,
        'total_cost': total_cost,
        'total_items': len(items)
    }

def export_to_pdf(plan_data: Dict[str, Any]) -> bytes:
    """Exporte la liste de courses en PDF."""
    # TODO: Implémenter avec reportlab ou weasyprint
    # Pour l'instant, retourner un PDF simple
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        from io import BytesIO
        
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        
        shopping_list = generate_shopping_list(plan_data)
        
        y = 750
        p.setFont("Helvetica-Bold", 16)
        p.drawString(100, y, "Liste de Courses")
        y -= 30
        
        p.setFont("Helvetica", 12)
        for item in shopping_list['items']:
            text = f"{item['name']}: {item['quantity']} {item['unit']}"
            p.drawString(100, y, text)
            y -= 20
            if y < 50:
                p.showPage()
                y = 750
        
        p.save()
        buffer.seek(0)
        return buffer.getvalue()
    except ImportError:
        # Fallback si reportlab n'est pas installé
        return b"PDF export requires reportlab library"

def export_to_excel(plan_data: Dict[str, Any]) -> bytes:
    """Exporte la liste de courses en Excel."""
    # TODO: Implémenter avec openpyxl ou pandas
    try:
        import pandas as pd
        from io import BytesIO
        
        shopping_list = generate_shopping_list(plan_data)
        
        df = pd.DataFrame(shopping_list['items'])
        output = BytesIO()
        
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Liste de Courses')
        
        output.seek(0)
        return output.getvalue()
    except ImportError:
        # Fallback si pandas/openpyxl n'est pas installé
        return b"Excel export requires pandas and openpyxl libraries"

