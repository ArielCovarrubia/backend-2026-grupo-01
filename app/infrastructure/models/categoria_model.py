from sqlalchemy import Boolean, Column, Integer, String
from sqlalchemy.orm import relationship, validates

from app.domain.categoria import clave_nombre_categoria
from app.infrastructure.database import Base


class CategoriaModel(Base):
    __tablename__ = "categorias"
    __table_args__ = {"sqlite_autoincrement": True}

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String(30), unique=True, index=True, nullable=False)
    nombre_normalizado = Column(String(120), unique=True, nullable=False)
    descripcion = Column(String(200), nullable=False)
    activa = Column(Boolean, default=True, nullable=False)
    orden_prioridad = Column(Integer, default=1, nullable=False)
    habitos = relationship("HabitoModel", back_populates="categoria")

    @validates("nombre")
    def _sincronizar_nombre_normalizado(self, _key: str, nombre: str) -> str:
        self.nombre_normalizado = clave_nombre_categoria(nombre)
        return nombre
