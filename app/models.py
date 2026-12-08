from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Equipo(Base):
    __tablename__ = "equipos"

    id = Column(Integer, primary_key=True, index=True)
    codigo_inventario = Column(String(50), unique=True, nullable=False, index=True)
    tipo = Column(String(50), nullable=False)
    marca = Column(String(80), nullable=False)
    modelo = Column(String(80), nullable=False)
    usuario_asignado = Column(String(120), nullable=True)
    estado = Column(String(30), nullable=False, default="operativo")
    creado_en = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    tickets = relationship(
        "Ticket",
        back_populates="equipo",
        cascade="all, delete-orphan",
    )


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    equipo_id = Column(Integer, ForeignKey("equipos.id", ondelete="CASCADE"), nullable=False, index=True)
    tipo_registro = Column(String(40), nullable=False)
    descripcion = Column(Text, nullable=False)
    estado = Column(String(30), nullable=False, default="abierto")
    creado_en = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    equipo = relationship("Equipo", back_populates="tickets")