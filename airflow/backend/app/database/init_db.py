"""
Script d'initialisation de la base de données.
Crée toutes les tables définies dans les modèles SQLAlchemy.
"""
from app.database.db import engine, Base
from app.models import (
    User, Profile, Medical, Recipe, RecipeIngredient,
    Ingredient, Plan, Feedback, TDEERecord
)

def init_db():
    """Crée toutes les tables dans la base de données."""
    print("Création des tables dans la base de données...")
    
    # Créer toutes les tables
    Base.metadata.create_all(bind=engine)
    
    print("SUCCESS - Tables creees avec succes!")
    print("\nTables créées:")
    for table_name in Base.metadata.tables.keys():
        print(f"  - {table_name}")

if __name__ == "__main__":
    init_db()

