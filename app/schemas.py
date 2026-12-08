from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

EstadoEquipo = Literal["operativo", "en_reparacion", "dado_de_baja"]
TipoRegistroTicket = Literal["fallo", "mantenimiento", "respaldo"]
EstadoTicket = Literal["abierto", "en_progreso", "cerrado"]


class EquipoBase(BaseModel):
    codigo_inventario: str = Field(..., min_length=2, max_length=50)
    tipo: str = Field(..., min_length=2, max_length=50)
    marca: str = Field(..., min_length=1, max_length=80)
    modelo: str = Field(..., min_length=1, max_length=80)
    usuario_asignado: Optional[str] = Field(default=None, max_length=120)
    estado: EstadoEquipo = "operativo"


class EquipoCreate(EquipoBase):
    pass


class EquipoUpdate(BaseModel):
    codigo_inventario: Optional[str] = Field(default=None, min_length=2, max_length=50)
    tipo: Optional[str] = Field(default=None, min_length=2, max_length=50)
    marca: Optional[str] = Field(default=None, min_length=1, max_length=80)
    modelo: Optional[str] = Field(default=None, min_length=1, max_length=80)
    usuario_asignado: Optional[str] = Field(default=None, max_length=120)
    estado: Optional[EstadoEquipo] = None


class EquipoResponse(EquipoBase):
    id: int
    creado_en: datetime

    model_config = ConfigDict(from_attributes=True)


class TicketBase(BaseModel):
    equipo_id: int = Field(..., gt=0)
    tipo_registro: TipoRegistroTicket
    descripcion: str = Field(..., min_length=5, max_length=2000)
    estado: EstadoTicket = "abierto"


class TicketCreate(TicketBase):
    pass


class TicketUpdate(BaseModel):
    tipo_registro: Optional[TipoRegistroTicket] = None
    descripcion: Optional[str] = Field(default=None, min_length=5, max_length=2000)
    estado: Optional[EstadoTicket] = None


class TicketResponse(TicketBase):
    id: int
    creado_en: datetime

    model_config = ConfigDict(from_attributes=True)