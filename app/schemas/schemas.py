from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# ==================== USER SCHEMAS ====================
class UserBase(BaseModel):
    username: str
    email: EmailStr
    documento: str
    role: str  # "Usuario", "Creador", "Administrador"


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None


class UserResponse(UserBase):
    id: int
    
    class Config:
        from_attributes = True


class UserDetailResponse(UserResponse):
    creator_games: List['GameResponse'] = []
    received_donations: List['DonationResponse'] = []
    comments: List['CommentResponse'] = []


# ==================== GAME SCHEMAS ====================
class GameBase(BaseModel):
    name: str
    description: str
    image_url: Optional[str] = None
    file_path: Optional[str] = None
    genre: Optional[str] = None
    platform: Optional[str] = None
    size: Optional[str] = None
    developer: Optional[str] = None
    release_date: Optional[str] = None


class GameCreate(GameBase):
    pass


class GameUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    file_path: Optional[str] = None
    genre: Optional[str] = None
    platform: Optional[str] = None
    size: Optional[str] = None
    developer: Optional[str] = None
    release_date: Optional[str] = None


class GameResponse(GameBase):
    id: int
    creator_id: int
    
    class Config:
        from_attributes = True


class GameDetailResponse(GameResponse):
    creator: Optional[UserResponse] = None
    donations: List['DonationResponse'] = []
    comments: List['CommentResponse'] = []


# ==================== COMMENT SCHEMAS ====================
class CommentBase(BaseModel):
    content: str


class CommentCreate(CommentBase):
    pass


class CommentResponse(CommentBase):
    id: int
    created_at: datetime
    user_id: int
    game_id: int
    
    class Config:
        from_attributes = True


# ==================== DONATION SCHEMAS ====================
class DonationBase(BaseModel):
    amount: float
    game_id: Optional[int] = None


class DonationCreate(DonationBase):
    creator_id: int


class DonationResponse(DonationBase):
    id: int
    timestamp: datetime
    donor_id: int
    creator_id: int
    transaction_ref: Optional[str] = None
    status: str
    
    class Config:
        from_attributes = True


# ==================== PASSWORD RESET SCHEMAS ====================
class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetVerify(BaseModel):
    email: EmailStr
    code: str


class PasswordReset(BaseModel):
    token: str
    new_password: str


# ==================== NOTIFICATION SCHEMAS ====================
class NotificationBase(BaseModel):
    title: str
    content: str
    image_url: Optional[str] = None


class NotificationCreate(NotificationBase):
    pass


class NotificationResponse(NotificationBase):
    id: int
    created_at: datetime
    creator_id: int
    
    class Config:
        from_attributes = True


# ==================== LOGIN SCHEMAS ====================
class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


# ==================== PAYMENT SCHEMAS ====================
class PaymentRequest(BaseModel):
    creator_id: int
    game_id: Optional[int] = None
    amount: float


class PaymentResponse(BaseModel):
    success: bool
    payment_url: str
    external_reference: str


# Update forward references
UserDetailResponse.model_rebuild()
GameDetailResponse.model_rebuild()
