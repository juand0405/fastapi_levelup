from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, Table, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timedelta
from app.db.database import Base

# Tabla de asociación para la relación muchos a muchos de juegos descargados
downloads = Table(
    'downloads',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('user.id'), primary_key=True),
    Column('game_id', Integer, ForeignKey('game.id'), primary_key=True)
)


class LoginLog(Base):
    __tablename__ = 'login_log'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relación para acceder al usuario desde el log
    user = relationship('User', back_populates='login_logs')


class User(Base):
    __tablename__ = 'user'
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    documento = Column(String(20), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # "Usuario", "Creador", "Administrador"
    
    # Relaciones
    creator_games = relationship('Game', back_populates='creator', cascade='all, delete-orphan', foreign_keys='Game.creator_id')
    donations_made = relationship('Donation', back_populates='donor', cascade='all, delete-orphan', foreign_keys='Donation.donor_id')
    received_donations = relationship('Donation', back_populates='creator', foreign_keys='Donation.creator_id')
    comments = relationship('Comment', back_populates='user', cascade='all, delete-orphan')
    downloaded_games = relationship(
        'Game', 
        secondary=downloads, 
        back_populates='downloaded_by'
    )
    login_logs = relationship('LoginLog', back_populates='user', cascade='all, delete-orphan')
    reset_tokens = relationship('PasswordResetToken', back_populates='user', cascade='all, delete-orphan')
    notifications_published = relationship('Notification', back_populates='creator', cascade='all, delete-orphan')


class Game(Base):
    __tablename__ = 'game'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=False)
    image_url = Column(String(255), nullable=True)
    file_path = Column(String(200), nullable=True)
    creator_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    
    # Especificaciones del juego
    genre = Column(String(100), nullable=True)
    platform = Column(String(100), nullable=True)
    size = Column(String(50), nullable=True)
    developer = Column(String(100), nullable=True)
    release_date = Column(String(50), nullable=True)
    
    # Relaciones
    creator = relationship('User', back_populates='creator_games', foreign_keys=[creator_id])
    donations = relationship('Donation', back_populates='game', cascade='all, delete-orphan')
    comments = relationship('Comment', back_populates='game', cascade='all, delete-orphan')
    downloaded_by = relationship(
        'User', 
        secondary=downloads, 
        back_populates='downloaded_games'
    )


class Comment(Base):
    __tablename__ = 'comment'
    
    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    user_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    game_id = Column(Integer, ForeignKey('game.id'), nullable=False)
    
    # Relaciones
    user = relationship('User', back_populates='comments')
    game = relationship('Game', back_populates='comments')


class Donation(Base):
    __tablename__ = 'donation'
    
    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    donor_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    game_id = Column(Integer, ForeignKey('game.id'), nullable=True)
    creator_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    transaction_ref = Column(String(100), unique=True, nullable=True)
    status = Column(String(20), default='PENDING', nullable=False)
    
    # Relaciones
    donor = relationship('User', back_populates='donations_made', foreign_keys=[donor_id])
    creator = relationship('User', back_populates='received_donations', foreign_keys=[creator_id])
    game = relationship('Game', back_populates='donations')


class PasswordResetToken(Base):
    __tablename__ = 'password_reset_token'
    
    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(100), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    expiration = Column(DateTime, nullable=False, default=lambda: datetime.utcnow() + timedelta(hours=1))
    
    # Relación
    user = relationship('User', back_populates='reset_tokens')


class Notification(Base):
    __tablename__ = 'notification'
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    image_url = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    creator_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    
    # Relación
    creator = relationship('User', back_populates='notifications_published')
