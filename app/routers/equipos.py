import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Equipo, Ticket
from app.schemas import EquipoCreate, EquipoResponse, EquipoUpdate, EstadoEquipo

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/equipos",
    tags=["Equipos"],
)


@router.get("/resumen")
def resumen_equipos(db: Session = Depends(get_db)):
    total_equipos = db.query(func.count(Equipo.id)).scalar() or 0

    conteo_estados = (
        db.query(Equipo.estado, func.count(Equipo.id))
        .group_by(Equipo.estado)
        .all()
    )
    por_estado = {
        "operativo": 0,
        "en_reparacion": 0,
        "dado_de_baja": 0,
    }
    for estado_db, cantidad in conteo_estados:
        por_estado[estado_db] = cantidad

    tickets_abiertos = (
        db.query(func.count(Ticket.id))
        .filter(Ticket.estado == "abierto")
        .scalar()
        or 0
    )

    return {
        "total_equipos": total_equipos,
        "por_estado": por_estado,
        "tickets_abiertos": tickets_abiertos,
    }


@router.post("/", response_model=EquipoResponse, status_code=status.HTTP_201_CREATED)
def crear_equipo(payload: EquipoCreate, db: Session = Depends(get_db)):
    equipo = Equipo(**payload.model_dump())
    db.add(equipo)
    try:
        db.commit()
        db.refresh(equipo)
    except IntegrityError:
        db.rollback()
        logger.warning(
            "Intento de crear equipo con codigo_inventario duplicado: %s",
            payload.codigo_inventario,
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un equipo con código de inventario '{payload.codigo_inventario}'",
        )

    logger.info("Equipo creado id=%s codigo=%s", equipo.id, equipo.codigo_inventario)
    return equipo


@router.get("/", response_model=list[EquipoResponse])
def listar_equipos(
    estado: Optional[EstadoEquipo] = Query(default=None),
    q: Optional[str] = Query(default=None, min_length=1, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Equipo)
    if estado is not None:
        query = query.filter(Equipo.estado == estado)
    if q is not None:
        patron = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Equipo.codigo_inventario.ilike(patron),
                Equipo.tipo.ilike(patron),
                Equipo.marca.ilike(patron),
                Equipo.modelo.ilike(patron),
                Equipo.usuario_asignado.ilike(patron),
            )
        )

    equipos = query.order_by(Equipo.id.asc()).offset(offset).limit(limit).all()
    logger.debug(
        "Listados %s equipos (estado=%s, q=%s, limit=%s, offset=%s)",
        len(equipos),
        estado,
        q,
        limit,
        offset,
    )
    return equipos


@router.get("/{equipo_id}", response_model=EquipoResponse)
def obtener_equipo(equipo_id: int, db: Session = Depends(get_db)):
    equipo = db.query(Equipo).filter(Equipo.id == equipo_id).first()
    if not equipo:
        logger.warning("Equipo no encontrado id=%s", equipo_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Equipo con id={equipo_id} no encontrado",
        )
    return equipo


@router.patch("/{equipo_id}", response_model=EquipoResponse)
def actualizar_equipo(
    equipo_id: int,
    payload: EquipoUpdate,
    db: Session = Depends(get_db),
):
    equipo = db.query(Equipo).filter(Equipo.id == equipo_id).first()
    if not equipo:
        logger.warning("Intento de actualizar equipo inexistente id=%s", equipo_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Equipo con id={equipo_id} no encontrado",
        )

    datos = payload.model_dump(exclude_unset=True)
    for campo, valor in datos.items():
        setattr(equipo, campo, valor)

    try:
        db.commit()
        db.refresh(equipo)
    except IntegrityError:
        db.rollback()
        logger.warning("Conflicto de integridad al actualizar equipo id=%s", equipo_id)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El código de inventario ya pertenece a otro equipo",
        )

    logger.info("Equipo actualizado id=%s campos=%s", equipo.id, list(datos.keys()))
    return equipo


@router.delete("/{equipo_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_equipo(
    equipo_id: int,
    forzar: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    equipo = db.query(Equipo).filter(Equipo.id == equipo_id).first()
    if not equipo:
        logger.warning("Intento de eliminar equipo inexistente id=%s", equipo_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Equipo con id={equipo_id} no encontrado",
        )

    if not forzar:
        tickets_activos = (
            db.query(func.count(Ticket.id))
            .filter(
                Ticket.equipo_id == equipo_id,
                Ticket.estado.in_(["abierto", "en_progreso"]),
            )
            .scalar()
            or 0
        )
        if tickets_activos > 0:
            logger.warning(
                "Bloqueada eliminacion de equipo id=%s por tener %s tickets activos",
                equipo_id,
                tickets_activos,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    f"El equipo tiene {tickets_activos} ticket(s) abierto(s) o en progreso. "
                    "Ciérralos primero o usa ?forzar=true para eliminar en cascada."
                ),
            )

    db.delete(equipo)
    db.commit()
    logger.info("Equipo eliminado id=%s (forzar=%s)", equipo_id, forzar)
    return None