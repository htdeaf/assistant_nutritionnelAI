from fastapi import Header, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from sqlalchemy.orm import Session
from .database.db import get_db
from .utils.jwt_handler import decode_access_token
from .services import user_service

# Schéma de sécurité pour Bearer token
security = HTTPBearer()

# Fonction de dépendance pour récupérer l'utilisateur actuel via JWT
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> int:
    """
    Décode le token JWT et retourne l'ID de l'utilisateur.
    Déclenche 401 si le token est manquant ou invalide.
    """
    token = credentials.credentials
    
    try:
        payload = decode_access_token(token)
        user_id = payload.get("user_id") or payload.get("sub")
        
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Données utilisateur manquantes dans le token.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Vérifier si l'utilisateur existe toujours dans la DB
        user = user_service.get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Utilisateur non trouvé.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return user_id
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token invalide: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )