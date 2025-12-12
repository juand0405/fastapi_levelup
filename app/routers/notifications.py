from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile
from sqlalchemy.orm import Session
import os
import uuid

from app.db.database import get_db
from app.schemas.schemas import NotificationCreate, NotificationResponse
from app.crud import crud
from app.security.security import get_current_user, get_current_creator
from app.models.models import User

router = APIRouter(prefix="/api/notifications", tags=["notifications"])

# Configuración de carpeta de uploads
UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@router.get("/", response_model=list[NotificationResponse])
def get_notifications(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Obtiene las notificaciones más recientes."""
    notifications = crud.get_all_notifications(db, skip=skip, limit=limit)
    return notifications


@router.get("/{notification_id}", response_model=NotificationResponse)
def get_notification(notification_id: int, db: Session = Depends(get_db)):
    """Obtiene una notificación específica."""
    notification = crud.get_notification(db, notification_id)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notificación no encontrada"
        )
    return notification


@router.get("/creator/{creator_id}", response_model=list[NotificationResponse])
def get_creator_notifications(creator_id: int, db: Session = Depends(get_db)):
    """Obtiene todas las notificaciones de un creador."""
    notifications = crud.get_notifications_by_creator(db, creator_id)
    return notifications


@router.post("/", response_model=NotificationResponse)
async def create_notification(
    notification: NotificationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_creator)
):
    """Crea una nueva notificación (solo creadores)."""
    db_notification = crud.create_notification(db, notification, current_user.id)
    return db_notification


@router.post("/with-image")
async def create_notification_with_image(
    title: str,
    content: str,
    image: UploadFile = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_creator)
):
    """Crea una notificación con imagen (solo creadores)."""
    try:
        image_url = None
        if image and image.filename != "": 
            # Generar nombre único
            unique_filename = f"{uuid.uuid4().hex}_{image.filename}"
            file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
            
            # Guardar archivo
            contents = await image.read()
            with open(file_path, "wb") as f:
                f.write(contents)
            
            image_url = unique_filename
        
        # Crear notificación
        notification = NotificationCreate(
            title=title,
            content=content,
            image_url=image_url
        )
        db_notification = crud.create_notification(db, notification, current_user.id)
        return db_notification
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al crear notificación: {str(e)}"
        )


@router.delete("/{notification_id}")
def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Elimina una notificación (solo el creador o admin)."""
    notification = crud.get_notification(db, notification_id)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notificación no encontrada"
        )
    
    if notification.creator_id != current_user.id and current_user.role.lower() != "administrador":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para eliminar esta notificación"
        )
    
    # Eliminar imagen si existe
    if notification.image_url:
        image_path = os.path.join(UPLOAD_FOLDER, notification.image_url)
        if os.path.exists(image_path):
            os.remove(image_path)
    
    crud.delete_notification(db, notification_id)
    return {"message": "Notificación eliminada exitosamente"}
