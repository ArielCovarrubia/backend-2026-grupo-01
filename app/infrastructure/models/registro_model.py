from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.infrastructure.database import Base


class RegistroHabitoModel(Base):
    __tablename__ = "registros_habito"
    __table_args__ = (
        UniqueConstraint("habito_id", "fecha_registro", name="uq_registros_habito_fecha"),
        {"sqlite_autoincrement": True},
    )

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    habito_id = Column(
        Integer, ForeignKey("habitos.id", ondelete="CASCADE"), nullable=False, index=True
    )

    fecha_registro = Column(Date, default=date.today, nullable=False)
    completado = Column(Boolean, default=True, nullable=False)
    valor_medido = Column(Float, nullable=True)
    nota = Column(String(200), nullable=True)
    creado_en = Column(DateTime, default=datetime.now, nullable=False)

    habito = relationship("HabitoModel", back_populates="registros")
