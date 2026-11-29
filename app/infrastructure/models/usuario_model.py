from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.orm import relationship

from app.infrastructure.database import Base


class UsuarioModel(Base):
    __tablename__ = "usuarios"
    __table_args__ = {"sqlite_autoincrement": True}

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(60), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    fecha_registro = Column(DateTime, default=datetime.now, nullable=False)
    zona_horaria = Column(String(50), default="America/Santiago", nullable=False)
    password_hash = Column(String(255), nullable=True)
    role = Column(String(20), nullable=False, default="usuario")
    intentos_fallidos = Column(Integer, nullable=False, default=0, server_default="0")
    bloqueado_hasta = Column(DateTime, nullable=True)
    token_version = Column(Integer, nullable=False, default=0, server_default="0")
    habitos = relationship("HabitoModel", back_populates="usuario", cascade="all, delete-orphan")
