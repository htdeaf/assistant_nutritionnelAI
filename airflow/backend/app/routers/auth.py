from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from fastapi.responses import JSONResponse

from ..database.db import get_db
from ..schemas.user_schema import UserCreate, UserLogin
from ..schemas.token_schema import Token, TokenRefresh
from ..utils.hashing import verify_password
from ..utils.jwt_handler import (
    create_access_token, 
    create_refresh_token, 
    decode_refresh_token
)
from ..services import user_service
from ..config import settings

router = APIRouter(
    tags=["Authentification"]
)

# ---------------------------------------------------
# 🔥 REGISTER
# ---------------------------------------------------
@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate, db: Session = Depends(get_db)):

    # Vérifier si l'utilisateur existe déjà
    db_user = user_service.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(400, "Email déjà enregistré.")

    # Création utilisateur + profil automatique
    new_user = user_service.create_user(db, user)

    return {
        "message": "Inscription réussie",
        "user_id": new_user.id,
        "email": new_user.email
    }


# ---------------------------------------------------
# 🔥 LOGIN
# ---------------------------------------------------
@router.post("/login", response_model=Token)
def login_for_access_token(user_credentials: UserLogin, db: Session = Depends(get_db)):

    user = user_service.get_user_by_email(db, email=user_credentials.email)

    if not user or not verify_password(user_credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Identifiants invalides",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Durée token
    access_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    # Tokens JWT
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id},
        expires_delta=access_expires
    )

    refresh_token = create_refresh_token(
        data={"sub": user.email, "user_id": user.id}
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user_id": user.id,
        "email": user.email
    }


# ---------------------------------------------------
# 🔥 REFRESH TOKEN
# ---------------------------------------------------
@router.post("/refresh", response_model=Token)
def refresh_access_token(token_refresh: TokenRefresh, db: Session = Depends(get_db)):

    try:
        payload = decode_refresh_token(token_refresh.refresh_token)
        user_id = payload.get("user_id")

        if not user_id:
            raise HTTPException(401, "Refresh token invalide")

        # Vérifier que l'utilisateur existe
        user = user_service.get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(401, "Utilisateur non trouvé")

        # Génération nouveau token
        access_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.email, "user_id": user.id},
            expires_delta=access_expires
        )

        return {
            "access_token": access_token,
            "token_type": "bearer"
        }

    except Exception as e:
        raise HTTPException(
            status_code=401,
            detail=f"Erreur lors du rafraîchissement : {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )
