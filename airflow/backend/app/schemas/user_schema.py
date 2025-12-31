from pydantic import BaseModel, EmailStr, Field
from typing import Optional

# Schéma de base (données partagées)
class UserBase(BaseModel):
    email: EmailStr
    is_active: Optional[bool] = True

# Schéma pour la création (ex: Inscription)
class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="Mot de passe de l'utilisateur")

# Schéma pour la connexion (sans l'ID ni is_active)
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Schéma pour la réponse (ce que l'API retourne)
class User(UserBase):
    id: int
    
    class Config:
        from_attributes = True # Permet la conversion depuis le modèle SQLAlchemy