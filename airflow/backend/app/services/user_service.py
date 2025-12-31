from sqlalchemy.orm import Session
from ..models.user import User
from ..models.profile import Profile
from ..schemas.user_schema import UserCreate
from ..utils.hashing import hash_password
from typing import Dict, Any

# --- Opérations Utilisateur ---

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def create_user(db: Session, user: UserCreate) -> User:
    hashed_password = hash_password(user.password)
    db_user = User(
        email=user.email, 
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Création automatique du profil initial (requis)
    create_initial_profile(db, db_user.id)
    
    return db_user

# --- Opérations Profil ---

def create_initial_profile(db: Session, user_id: int):
    # Création d'un profil minimal par défaut après l'inscription
    db_profile = Profile(
        user_id=user_id,
        age=25, # Valeurs par défaut pour forcer l'utilisateur à mettre à jour
        gender='male',
        weight=70.0,
        height=175.0,
        activity_level='sedentary',
        goal='maintenance'
    )
    db.add(db_profile)
    db.commit()
    db.refresh(db_profile)
    return db_profile

def get_user_by_id(db: Session, user_id: int):
    """Récupère un utilisateur par son ID."""
    return db.query(User).filter(User.id == user_id).first()

def get_full_profile_data(db: Session, user_id: int) -> Dict[str, Any]:
    """Récupère toutes les données du profil, médicales incluses."""
    from ..models.medical import Medical
    
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    medical = db.query(Medical).filter(Medical.user_id == user_id).order_by(Medical.date_recorded.desc()).first()
    
    if profile:
        data = {
            'user_id': user_id,
            'age': profile.age,
            'gender': profile.gender,
            'weight': profile.weight,
            'height': profile.height,
            'activity_level': profile.activity_level,
            'goal': profile.goal,
            'allergies': profile.allergies or '',
            'dietary_restrictions': profile.dietary_restrictions or '',
            'predicted_tdee': profile.predicted_tdee
        }
        
        # Ajouter les données médicales si disponibles
        if medical:
            data['medical_data'] = {
                'blood_sugar': medical.blood_sugar,
                'cholesterol_ldl': medical.cholesterol_ldl,
                'cholesterol_hdl': medical.cholesterol_hdl,
                'vitamin_d': medical.vitamin_d,
                'blood_pressure_systolic': medical.blood_pressure_systolic,
                'blood_pressure_diastolic': medical.blood_pressure_diastolic,
                'triglycerides': medical.triglycerides
            }
        else:
            data['medical_data'] = {}
        
        return data
    return None