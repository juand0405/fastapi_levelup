from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import uuid

from app.db.database import get_db
from app.schemas.schemas import DonationCreate, DonationResponse, PaymentRequest, PaymentResponse
from app.crud import crud
from app.security.security import get_current_user
from app.models.models import User

router = APIRouter(prefix="/api/donations", tags=["donations"])


@router.get("/", response_model=list[DonationResponse])
def get_donations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Obtiene todas las donaciones."""
    # Nota: En producción, esto debería estar limitado a admin
    donations = db.query(crud.Donation).offset(skip).limit(limit).all()
    return donations


@router.get("/creator/{creator_id}", response_model=list[DonationResponse])
def get_creator_donations(
    creator_id: int,
    db: Session = Depends(get_db)
):
    """Obtiene todas las donaciones recibidas por un creador."""
    donations = crud.get_donations_by_creator(db, creator_id)
    return donations


@router.get("/donor/{donor_id}", response_model=list[DonationResponse])
def get_donor_donations(
    donor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtiene todas las donaciones realizadas por un usuario."""
    if donor_id != current_user.id and current_user.role.lower() != "administrador":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para ver estas donaciones"
        )
    
    donations = crud.get_donations_by_donor(db, donor_id)
    return donations


@router.post("/", response_model=DonationResponse)
def create_donation(
    donation: DonationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Crea una nueva donación."""
    # Validar que el creador existe
    creator = crud.get_user(db, donation.creator_id)
    if not creator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Creador no encontrado"
        )
    
    # Validar que el juego existe (si se proporciona)
    if donation.game_id:
        game = crud.get_game(db, donation.game_id)
        if not game:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Juego no encontrado"
            )
    
    # Crear donación
    db_donation = crud.create_donation(db, donation, current_user.id)
    return db_donation


@router.post("/create-payment", response_model=PaymentResponse)
def create_payment(
    payment: PaymentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Crea una preferencia de pago para una donación."""
    
    # Validar que el creador existe
    creator = crud.get_user(db, payment.creator_id)
    if not creator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Creador no encontrado"
        )
    
    # Validar que el juego existe (si se proporciona)
    if payment.game_id:
        game = crud.get_game(db, payment.game_id)
        if not game:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Juego no encontrado"
            )
    
    # Generar referencia externa única
    external_reference = f"donation_{uuid.uuid4().hex[:12]}"
    
    # TODO: Integrar con pasarela de pago (Wompi, Mercado Pago, etc.)
    # Por ahora, devolvemos una URL de ejemplo
    
    payment_url = (
        f"https://checkout.example.com/pago?"
        f"ref={external_reference}&amount={payment.amount}"
    )
    
    return {
        "success": True,
        "payment_url": payment_url,
        "external_reference": external_reference
    }


@router.post("/webhook-pago")
def payment_webhook(db: Session = Depends(get_db)):
    """
    Webhook para recibir notificaciones de la pasarela de pago.
    Esta ruta es llamada por el servidor de la pasarela de pago
    para notificar el estado final de una transacción.
    """
    # TODO: Implementar lógica de webhook
    return {"status": "ok"}


@router.get("/history")
def donation_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtiene el historial de donaciones recibidas por el creador actual.
    """
    if current_user.role.lower() != "creador":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo los creadores pueden ver su historial de donaciones"
        )
    
    donations = crud.get_donations_by_creator(db, current_user.id)
    return donations
