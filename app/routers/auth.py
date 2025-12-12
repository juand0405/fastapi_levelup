from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
import random

from app.db.database import get_db
from app.schemas.schemas import (
    UserCreate, LoginRequest, LoginResponse, UserResponse,
    PasswordResetRequest, PasswordResetVerify, PasswordReset
)
from app.crud import crud
from app.security.security import (
    verify_password, create_access_token, get_password_hash,
    ACCESS_TOKEN_EXPIRE_MINUTES, get_current_user
)
from app.models.models import User

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    """Registra un nuevo usuario."""
    
    # Validar que el usuario no exista
    db_user_username = crud.get_user_by_username(db, user.username)
    if db_user_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El nombre de usuario ya existe"
        )
    
    db_user_email = crud.get_user_by_email(db, user.email)
    if db_user_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo electrónico ya está registrado"
        )
    
    db_user_documento = crud.get_user_by_documento(db, user.documento)
    if db_user_documento:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El documento ya está registrado"
        )
    
    # Crear usuario
    db_user = crud.create_user(db, user)
    return db_user


@router.post("/login", response_model=LoginResponse)
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    """Inicia sesión y devuelve un token JWT."""
    
    # Buscar usuario
    user = crud.get_user_by_username(db, credentials.username)
    if not user or not verify_password(credentials.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos"
        )
    
    # Registrar login
    crud.create_login_log(db, user.id)
    
    # Crear token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }


@router.post("/token")
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """Endpoint alternativo para obtener token (compatible con Swagger)."""
    user = crud.get_user_by_username(db, form_data.username)
    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/request-password-reset")
def request_password_reset(
    request: PasswordResetRequest,
    db: Session = Depends(get_db)
):
    """Solicita un código de restablecimiento de contraseña."""
    user = crud.get_user_by_email(db, request.email)
    
    if not user:
        # Por seguridad, no indicar si el usuario existe
        return {"message": "Si el correo existe, se ha enviado un código de verificación"}
    
    # Generar código aleatorio
    code = str(random.randint(100000, 999999))
    
    # Guardar token
    crud.create_password_reset_token(db, user.id, code)
    
    # TODO: Enviar correo con el código
    # send_password_reset_email(user.email, code)
    
    return {"message": "Se ha enviado un código de verificación a tu correo electrónico"}


@router.post("/verify-code")
def verify_code(
    request: PasswordResetVerify,
    db: Session = Depends(get_db)
):
    """Verifica el código de restablecimiento de contraseña."""
    user = crud.get_user_by_email(db, request.email)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )
    
    token = crud.get_password_reset_token(db, request.code)
    
    if not token or token.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El código es incorrecto"
        )
    
    if token.expiration < __import__('datetime').datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El código ha expirado"
        )
    
    return {"message": "Código verificado", "token": token.token}


@router.post("/reset-password")
def reset_password(
    request: PasswordReset,
    db: Session = Depends(get_db)
):
    """Restablece la contraseña del usuario."""
    token = crud.get_password_reset_token(db, request.token)
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token inválido"
        )
    
    if token.expiration < __import__('datetime').datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El token ha expirado"
        )
    
    user = token.user
    user.password = get_password_hash(request.new_password)
    db.commit()
    
    # Eliminar token
    crud.delete_password_reset_token(db, token.id)
    
    return {"message": "Contraseña actualizada exitosamente"}


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Obtiene la información del usuario actual."""
    return current_user
