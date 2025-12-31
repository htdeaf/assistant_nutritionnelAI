import sys
import os

# Ajouter le répertoire parent au PATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.db import engine, Base
from app.models import (
    user, profile, medical, recipe,
    ingredient, plan, feedback, tdee
)

def create_tables():
    print("=" * 60)
    print(" Création des tables PostgreSQL...")
    print("=" * 60)

    print("PostgreSQL DB URL:", engine.url)  # Vérifie l'URL utilisée

    try:
        # Création automatique de toutes les tables
        Base.metadata.create_all(bind=engine)

        print("\nTables créées avec succès !")
        print("\nTables détectées :")
        for table_name in sorted(Base.metadata.tables.keys()):
            print(f"   {table_name}")

        print("\n" + "=" * 60)
        print(" Base PostgreSQL initialisée avec succès !")
        print("=" * 60)

    except Exception as e:
        print(f"\n Erreur lors de la création des tables : {e}")
        sys.exit(1)

if __name__ == "__main__":
    create_tables()
