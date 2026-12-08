import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Equipo, Ticket
from app.schemas import EstadoTicket, TicketCreate, TicketResponse, TicketUpdate

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/tickets",
    tags=["Tickets"],
)


@router.post("/", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
def crear_ticket(payload: TicketCreate, db: Session = Depends(get_db)):
    equipo = db.query(Equipo).filter(Equipo.id == payload.equipo_id).first()
    if not equipo:
        logger.warning(
            "Intento de crear ticket para equipo inexistente equipo_id=%s",
            payload.equipo_id,
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe un equipo con id={payload.equipo_id} para asociar el ticket",
        )

    ticket = Ticket(**payload.model_dump())
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    logger.info(
        "Ticket creado id=%s equipo_id=%s tipo=%s",
        ticket.id,
        ticket.equipo_id,
        ticket.tipo_registro,
    )
    return ticket


@router.get("/", response_model=list[TicketResponse])
def listar_tickets(
    estado: Optional[EstadoTicket] = Query(default=None),
    equipo_id: Optional[int] = Query(default=None, gt=0),
    q: Optional[str] = Query(default=None, min_length=1, max_length=200),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Ticket)
    if estado is not None:
        query = query.filter(Ticket.estado == estado)
    if equipo_id is not None:
        query = query.filter(Ticket.equipo_id == equipo_id)
    if q is not None:
        patron = f"%{q.strip()}%"
        query = query.filter(Ticket.descripcion.ilike(patron))

    tickets = query.order_by(Ticket.id.asc()).offset(offset).limit(limit).all()
    logger.debug(
        "Listados %s tickets (estado=%s, equipo_id=%s, q=%s, limit=%s, offset=%s)",
        len(tickets),
        estado,
        equipo_id,
        q,
        limit,
        offset,
    )
    return tickets


@router.get("/{ticket_id}", response_model=TicketResponse)
def obtener_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        logger.warning("Ticket no encontrado id=%s", ticket_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ticket con id={ticket_id} no encontrado",
        )
    return ticket


@router.patch("/{ticket_id}", response_model=TicketResponse)
def actualizar_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        logger.warning("Intento de actualizar ticket inexistente id=%s", ticket_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ticket con id={ticket_id} no encontrado",
        )

    datos = payload.model_dump(exclude_unset=True)
    for campo, valor in datos.items():
        setattr(ticket, campo, valor)

    db.commit()
    db.refresh(ticket)
    logger.info("Ticket actualizado id=%s campos=%s", ticket.id, list(datos.keys()))
    return ticket


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        logger.warning("Intento de eliminar ticket inexistente id=%s", ticket_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ticket con id={ticket_id} no encontrado",
        )

    db.delete(ticket)
    db.commit()
    logger.info("Ticket eliminado id=%s", ticket_id)
    return None