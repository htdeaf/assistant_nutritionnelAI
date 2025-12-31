#!/usr/bin/env python3
"""
Script de migration pour télécharger les images des recettes existantes
et mettre à jour les URLs dans la base de données.
"""

import os
import sys
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine, text

# 🔹 Ajouter le dossier backend au path pour importer les modules correctement
sys.path.append(os.path.dirname(__file__))          # scripts/
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))  # backend/

from app.config import settings
from app.utils.image_utils import download_image

def migrate_recipe_images():
    """
    Migre les images des recettes existantes en les téléchargeant localement.
    """
    # Configuration de la base de données
    database_url = settings.DATABASE_URL
    engine = create_engine(database_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Chemin vers le répertoire des images statiques
    static_images_dir = os.path.join(os.path.dirname(__file__), "..", "static", "images")
    os.makedirs(static_images_dir, exist_ok=True)

    session = SessionLocal()

    try:
        # Récupérer les recettes avec des URLs externes
        result = session.execute(text("""
            SELECT id, title, api_id, image_url
            FROM recipes
            WHERE image_url IS NOT NULL
            AND image_url LIKE 'http%'
            LIMIT 1000  -- Traiter par lots pour éviter les timeouts
        """))

        recipes_to_update = result.fetchall()

        print(f"Trouvé {len(recipes_to_update)} recettes avec des images externes à migrer")

        updated_count = 0
        failed_count = 0

        for recipe_id, title, api_id, image_url in recipes_to_update:
            try:
                print(f"Traitement de la recette: {title} (api_id: {api_id})")

                # Télécharger l'image
                local_path = download_image(image_url, static_images_dir, api_id)

                if local_path:
                    # Mettre à jour la base de données avec le chemin local relatif
                    local_url = f"/static/images/{local_path}"
                    session.execute(text("""
                        UPDATE recipes
                        SET image_url = :local_url, updated_at = CURRENT_TIMESTAMP
                        WHERE id = :recipe_id
                    """), {"local_url": local_url, "recipe_id": recipe_id})

                    print(f"Image migrée: {image_url} -> {local_url}")
                    updated_count += 1
                else:
                    print(f"Échec du téléchargement pour: {title} ({image_url})")
                    failed_count += 1

            except Exception as e:
                print(f"Erreur lors du traitement de {title}: {e}")
                failed_count += 1

        # Commit des changements
        session.commit()

        print("\n=== RÉSULTATS DE LA MIGRATION ===")
        print(f"Images migrées avec succès: {updated_count}")
        print(f"Échecs: {failed_count}")
        print(f"Total traité: {len(recipes_to_update)}")

    except Exception as e:
        print(f"Erreur générale: {e}")
        session.rollback()
    finally:
        session.close()


if __name__ == "__main__":
    migrate_recipe_images()
