from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile
from sqlalchemy.orm import Session
import os
import uuid
from pathlib import Path

from app.db.database import get_db
from app.schemas.schemas import GameCreate, GameUpdate, GameResponse, GameDetailResponse, CommentCreate, CommentResponse
from app.crud import crud
from app.security.security import get_current_user, get_current_creator
from app.models.models import User

router = APIRouter(prefix="/app/games", tags=["games"])

# Configuración de carpeta de uploads
UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

 
@router.get("/", response_model=list[GameResponse])
def get_games(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Obtiene todos los juegos."""
    games = crud.get_all_games(db, skip=skip, limit=limit)
    return games


@router.get("/{game_id}", response_model=GameDetailResponse)
def get_game(game_id: int, db: Session = Depends(get_db)):
    """Obtiene un juego específico."""
    game = crud.get_game(db, game_id)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Juego no encontrado"
        )
    return game


@router.post("/", response_model=GameResponse)
def create_game(
    game: GameCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_creator)
):
    """Crea un nuevo juego (solo creadores)."""
    db_game = crud.create_game(db, game, current_user.id)
    return db_game


@router.put("/{game_id}", response_model=GameResponse)
def update_game(
    game_id: int,
    game_update: GameUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Actualiza un juego (solo el creador)."""
    game = crud.get_game(db, game_id)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Juego no encontrado"
        )
    
    if game.creator_id != current_user.id and current_user.role.lower() != "administrador":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para actualizar este juego"
        )
    
    updated_game = crud.update_game(db, game_id, game_update)
    return updated_game


@router.delete("/{game_id}")
def delete_game(
    game_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Elimina un juego (solo el creador o admin)."""
    game = crud.get_game(db, game_id)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Juego no encontrado"
        )
    
    if game.creator_id != current_user.id and current_user.role.lower() != "administrador":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para eliminar este juego"
        )
    
    crud.delete_game(db, game_id)
    return {"message": "Juego eliminado exitosamente"}


@router.get("/creator/{creator_id}", response_model=list[GameResponse])
def get_creator_games(creator_id: int, db: Session = Depends(get_db)):
    """Obtiene todos los juegos de un creador."""
    games = crud.get_games_by_creator(db, creator_id)
    return games


@router.post("/{game_id}/download")
def download_game(
    game_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Registra la descarga de un juego."""
    game = crud.get_game(db, game_id)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Juego no encontrado"
        )
    
    crud.add_game_download(db, current_user.id, game_id)
    return {"message": "Descarga registrada"}


@router.get("/{game_id}/comments", response_model=list[CommentResponse])
def get_game_comments(game_id: int, db: Session = Depends(get_db)):
    """Obtiene todos los comentarios de un juego."""
    game = crud.get_game(db, game_id)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Juego no encontrado"
        )
    
    comments = crud.get_comments_by_game(db, game_id)
    return comments


@router.post("/{game_id}/comments", response_model=CommentResponse)
def create_game_comment(
    game_id: int,
    comment: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Crea un comentario en un juego."""
    game = crud.get_game(db, game_id)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Juego no encontrado"
        )
    
    db_comment = crud.create_comment(db, comment, current_user.id, game_id)
    return db_comment


@router.delete("/comments/{comment_id}")
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Elimina un comentario (solo el autor o admin)."""
    comment = crud.get_comment(db, comment_id)
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comentario no encontrado"
        )
    
    if comment.user_id != current_user.id and current_user.role.lower() != "administrador":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para eliminar este comentario"
        )
    
    crud.delete_comment(db, comment_id)
    return {"message": "Comentario eliminado exitosamente"}


@router.post("/{game_id}/upload-file")
async def upload_game_file(
    game_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Carga el archivo del juego."""
    game = crud.get_game(db, game_id)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Juego no encontrado"
        )
    
    if game.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para cargar archivos en este juego"
        )
    
    try:
        # Generar nombre único
        unique_filename = f"{uuid.uuid4().hex}_{file.filename}"
        file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
        
        # Guardar archivo
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)
        
        # Actualizar juego
        game.file_path = unique_filename
        db.commit()
        
        return {"filename": unique_filename, "message": "Archivo cargado exitosamente"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al cargar archivo: {str(e)}"
        )
