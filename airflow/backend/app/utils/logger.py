import logging

# Configuration de base
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
        # logging.FileHandler("app.log") # Ajouter pour le logging sur fichier
    ]
)

# Créer un logger spécifique
def get_logger(name: str):
    """Retourne un logger nommé pour un module donné."""
    return logging.getLogger(name)

# Exemple d'utilisation
logger = get_logger(__name__)
logger.info("Le logger est configuré et prêt.")