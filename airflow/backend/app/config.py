import os
from dotenv import load_dotenv

# Charger le fichier .env
dotenv_path = os.path.join(os.path.dirname(__file__), "..", "..", ".env")
load_dotenv(dotenv_path)

class Settings:
    # Base de données SQLite
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", "sqlite:///./nutrition.db"
    )

    # JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "default_secret_key")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

    # API externes - Edamam
    EDAMAM_ACCOUNT_USER: str = os.getenv("EDAMAM_ACCOUNT_USER", "")
    EDAMAM_APP_ID: str = os.getenv("EDAMAM_APP_ID", "")
    EDAMAM_APP_KEY: str = os.getenv("EDAMAM_APP_KEY", "")

    # Mode debug
    DEBUG: bool = os.getenv("DEBUG", "True").lower() in ("true", "1", "t")

settings = Settings()
