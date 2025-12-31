from pydantic import BaseModel, Field

class Token(BaseModel):
    """Schéma pour le token d'accès JWT."""
    access_token: str
    refresh_token: str = Field(None, description="Token de rafraîchissement (optionnel)")
    token_type: str = Field("bearer")

class TokenRefresh(BaseModel):
    """Schéma pour la demande de rafraîchissement de token."""
    refresh_token: str = Field(..., description="Token de rafraîchissement")

class TokenData(BaseModel):
    """Schéma pour les données encodées dans le token."""
    email: str = Field(None)
    user_id: int = Field(None)