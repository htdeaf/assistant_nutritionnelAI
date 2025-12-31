from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from ..config import settings

# URL de base de données depuis .env
SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL

# Engine de base de données
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# Gestion des sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base pour tous les modèles SQLAlchemy
Base = declarative_base()

# Dépendance FastAPI pour obtenir la session DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
