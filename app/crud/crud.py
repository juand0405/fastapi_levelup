from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.models import User, Game, Comment, Donation, Notification, PasswordResetToken, LoginLog
from app.schemas.schemas import (
    UserCreate, UserUpdate, GameCreate, GameUpdate, CommentCreate,
    DonationCreate, NotificationCreate
)
from app.security.security import get_password_hash, verify_password
from datetime import datetime, timedelta


# ==================== USER CRUD ====================
def get_user(db: Session, user_id: int):
    """Obtiene un usuario por ID."""
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str):
    """Obtiene un usuario por nombre de usuario."""
    return db.query(User).filter(func.lower(User.username) == username.lower()).first()


def get_user_by_email(db: Session, email: str):
    """Obtiene un usuario por email."""
    return db.query(User).filter(User.email == email).first()


def get_user_by_documento(db: Session, documento: str):
    """Obtiene un usuario por documento."""
    return db.query(User).filter(User.documento == documento).first()


def get_all_users(db: Session, skip: int = 0, limit: int = 100):
    """Obtiene todos los usuarios."""
    return db.query(User).offset(skip).limit(limit).all()


def create_user(db: Session, user: UserCreate):
    """Crea un nuevo usuario."""
    db_user = User(
        username=user.username,
        email=user.email,
        documento=user.documento,
        password=get_password_hash(user.password),
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_id: int, user_update: UserUpdate):
    """Actualiza un usuario."""
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    
    if user_update.username:
        db_user.username = user_update.username
    if user_update.email:
        db_user.email = user_update.email
    if user_update.password:
        db_user.password = get_password_hash(user_update.password)
    
    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int):
    """Elimina un usuario."""
    db_user = get_user(db, user_id)
    if db_user:
        db.delete(db_user)
        db.commit()
    return db_user


# ==================== GAME CRUD ====================
def get_game(db: Session, game_id: int):
    """Obtiene un juego por ID."""
    return db.query(Game).filter(Game.id == game_id).first()


def get_all_games(db: Session, skip: int = 0, limit: int = 100):
    """Obtiene todos los juegos."""
    return db.query(Game).offset(skip).limit(limit).all()


def get_games_by_creator(db: Session, creator_id: int):
    """Obtiene todos los juegos de un creador."""
    return db.query(Game).filter(Game.creator_id == creator_id).all()


def create_game(db: Session, game: GameCreate, creator_id: int):
    """Crea un nuevo juego."""
    db_game = Game(
        name=game.name,
        description=game.description,
        image_url=game.image_url,
        file_path=game.file_path,
        genre=game.genre,
        platform=game.platform,
        size=game.size,
        developer=game.developer,
        release_date=game.release_date,
        creator_id=creator_id
    )
    db.add(db_game)
    db.commit()
    db.refresh(db_game)
    return db_game


def update_game(db: Session, game_id: int, game_update: GameUpdate):
    """Actualiza un juego."""
    db_game = get_game(db, game_id)
    if not db_game:
        return None
    
    update_data = game_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_game, field, value)
    
    db.commit()
    db.refresh(db_game)
    return db_game


def delete_game(db: Session, game_id: int):
    """Elimina un juego."""
    db_game = get_game(db, game_id)
    if db_game:
        db.delete(db_game)
        db.commit()
    return db_game


# ==================== COMMENT CRUD ====================
def get_comment(db: Session, comment_id: int):
    """Obtiene un comentario por ID."""
    return db.query(Comment).filter(Comment.id == comment_id).first()


def get_comments_by_game(db: Session, game_id: int):
    """Obtiene todos los comentarios de un juego."""
    return db.query(Comment).filter(Comment.game_id == game_id).all()


def create_comment(db: Session, comment: CommentCreate, user_id: int, game_id: int):
    """Crea un nuevo comentario."""
    db_comment = Comment(
        content=comment.content,
        user_id=user_id,
        game_id=game_id
    )
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment


def delete_comment(db: Session, comment_id: int):
    """Elimina un comentario."""
    db_comment = get_comment(db, comment_id)
    if db_comment:
        db.delete(db_comment)
        db.commit()
    return db_comment


# ==================== DONATION CRUD ====================
def get_donation(db: Session, donation_id: int):
    """Obtiene una donación por ID."""
    return db.query(Donation).filter(Donation.id == donation_id).first()


def get_donations_by_creator(db: Session, creator_id: int):
    """Obtiene todas las donaciones recibidas por un creador."""
    return db.query(Donation).filter(Donation.creator_id == creator_id).all()


def get_donations_by_donor(db: Session, donor_id: int):
    """Obtiene todas las donaciones realizadas por un usuario."""
    return db.query(Donation).filter(Donation.donor_id == donor_id).all()


def create_donation(db: Session, donation: DonationCreate, donor_id: int):
    """Crea una nueva donación."""
    db_donation = Donation(
        amount=donation.amount,
        donor_id=donor_id,
        creator_id=donation.creator_id,
        game_id=donation.game_id,
        status='PENDING'
    )
    db.add(db_donation)
    db.commit()
    db.refresh(db_donation)
    return db_donation


def update_donation_status(db: Session, donation_id: int, status: str, transaction_ref: str = None):
    """Actualiza el estado de una donación."""
    db_donation = get_donation(db, donation_id)
    if db_donation:
        db_donation.status = status
        if transaction_ref:
            db_donation.transaction_ref = transaction_ref
        db.commit()
        db.refresh(db_donation)
    return db_donation


# ==================== NOTIFICATION CRUD ====================
def get_notification(db: Session, notification_id: int):
    """Obtiene una notificación por ID."""
    return db.query(Notification).filter(Notification.id == notification_id).first()


def get_all_notifications(db: Session, skip: int = 0, limit: int = 10):
    """Obtiene todas las notificaciones ordenadas por fecha."""
    return db.query(Notification).order_by(Notification.created_at.desc()).offset(skip).limit(limit).all()


def get_notifications_by_creator(db: Session, creator_id: int):
    """Obtiene todas las notificaciones de un creador."""
    return db.query(Notification).filter(Notification.creator_id == creator_id).order_by(Notification.created_at.desc()).all()


def create_notification(db: Session, notification: NotificationCreate, creator_id: int):
    """Crea una nueva notificación."""
    db_notification = Notification(
        title=notification.title,
        content=notification.content,
        image_url=notification.image_url,
        creator_id=creator_id
    )
    db.add(db_notification)
    db.commit()
    db.refresh(db_notification)
    return db_notification


def delete_notification(db: Session, notification_id: int):
    """Elimina una notificación."""
    db_notification = get_notification(db, notification_id)
    if db_notification:
        db.delete(db_notification)
        db.commit()
    return db_notification


# ==================== PASSWORD RESET TOKEN CRUD ====================
def create_password_reset_token(db: Session, user_id: int, token: str):
    """Crea un token de restablecimiento de contraseña."""
    # Eliminar tokens anteriores
    db.query(PasswordResetToken).filter(PasswordResetToken.user_id == user_id).delete()
    db.commit()
    
    db_token = PasswordResetToken(
        token=token,
        user_id=user_id,
        expiration=datetime.utcnow() + timedelta(hours=1)
    )
    db.add(db_token)
    db.commit()
    db.refresh(db_token)
    return db_token


def get_password_reset_token(db: Session, token: str):
    """Obtiene un token de restablecimiento de contraseña."""
    return db.query(PasswordResetToken).filter(PasswordResetToken.token == token).first()


def delete_password_reset_token(db: Session, token_id: int):
    """Elimina un token de restablecimiento de contraseña."""
    db_token = db.query(PasswordResetToken).filter(PasswordResetToken.id == token_id).first()
    if db_token:
        db.delete(db_token)
        db.commit()
    return db_token


# ==================== LOGIN LOG CRUD ====================
def create_login_log(db: Session, user_id: int):
    """Registra un login de usuario."""
    db_log = LoginLog(user_id=user_id)
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log


# ==================== DOWNLOAD CRUD ====================
def add_game_download(db: Session, user_id: int, game_id: int):
    """Registra la descarga de un juego por un usuario."""
    user = get_user(db, user_id)
    game = get_game(db, game_id)
    
    if user and game and game not in user.downloaded_games:
        user.downloaded_games.append(game)
        db.commit()
    return user


def get_user_downloads(db: Session, user_id: int):
    """Obtiene todos los juegos descargados por un usuario."""
    user = get_user(db, user_id)
    return user.downloaded_games if user else []
