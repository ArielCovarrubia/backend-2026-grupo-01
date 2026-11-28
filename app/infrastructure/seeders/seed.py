import os
from collections.abc import Mapping
from contextlib import nullcontext
from dataclasses import dataclass, field
from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.domain.categoria import Categoria
from app.domain.habito import Habito
from app.domain.registro_habito import RegistroHabito
from app.domain.usuario import Usuario
from app.infrastructure.database import SessionLocal
from app.infrastructure.repositories import (
    categoria_repository,
    habito_repository,
    registro_repository,
    usuario_repository,
)
from app.infrastructure.security.passwords import hash_password

PASSWORD_MIN_LENGTH = 12
PASSWORD_MAX_LENGTH = 128


class SemillaError(Exception):
    """La configuración o los datos existentes impiden ejecutar el seeder."""


@dataclass(frozen=True)
class CuentaSemilla:
    name: str
    email: str
    role: str
    password: str = field(repr=False)


@dataclass(frozen=True)
class HabitoSemilla:
    nombre: str
    categoria: str
    frecuencia_semanal: int
    valor_hoy: float | None = None
    nota_hoy: str | None = None


CATEGORIAS = {
    "Salud": "Hábitos relacionados con el bienestar físico y mental",
    "Estudio": "Hábitos para el desarrollo académico y profesional",
    "Deporte": "Actividad física y ejercicio regular",
}

HABITOS_ADMIN = (HabitoSemilla("Repasar apuntes de clase", "Estudio", 5),)

HABITOS_USUARIO = (
    HabitoSemilla("Beber 2 litros de agua", "Salud", 7, 2.0, "Meta cumplida"),
    HabitoSemilla("Ir al gimnasio", "Deporte", 4, 1.5, "Rutina de piernas completada"),
)


def _leer_cuenta(
    entorno: Mapping[str, str], prefijo: str, name: str, email: str, role: str
) -> CuentaSemilla:
    password = entorno.get(f"{prefijo}_PASSWORD", "")
    longitud_valida = PASSWORD_MIN_LENGTH <= len(password) <= PASSWORD_MAX_LENGTH
    if not longitud_valida or not password.strip():
        raise SemillaError(
            f"Define {prefijo}_PASSWORD con {PASSWORD_MIN_LENGTH} a "
            f"{PASSWORD_MAX_LENGTH} caracteres."
        )
    email = entorno.get(f"{prefijo}_EMAIL") or email
    return CuentaSemilla(name, email.strip().lower(), role, password)


def _leer_cuentas(entorno: Mapping[str, str]) -> tuple[CuentaSemilla, CuentaSemilla]:
    admin = _leer_cuenta(
        entorno, "SEED_ADMIN", "Administrador Demo", "admin@example.com", "admin"
    )
    usuario = _leer_cuenta(
        entorno, "SEED_USER", "Usuario Demo", "demo@example.com", "usuario"
    )
    if admin.email == usuario.email:
        raise SemillaError("Las cuentas de demostración necesitan correos distintos.")
    return admin, usuario


def _buscar_cuenta(cuenta: CuentaSemilla, db: Session) -> Usuario | None:
    existente = usuario_repository.obtener_por_email(cuenta.email, db=db)
    if existente is not None and existente.role != cuenta.role:
        raise SemillaError(
            f"{cuenta.email} ya existe con el rol '{existente.role}'. Usa otro correo."
        )
    return existente


def _crear_cuenta(cuenta: CuentaSemilla, db: Session) -> Usuario:
    usuario = Usuario(
        id=0,
        name=cuenta.name,
        email=cuenta.email,
        password_hash=hash_password(cuenta.password),
        role=cuenta.role,
    )
    return usuario_repository.guardar(usuario, db=db)


def _obtener_o_crear_categoria(nombre: str, db: Session) -> Categoria:
    existente = categoria_repository.obtener_por_nombre(nombre, db=db)
    if existente is not None:
        return existente
    categoria = Categoria(id=0, nombre=nombre, descripcion=CATEGORIAS[nombre])
    return categoria_repository.guardar(categoria, db=db)


def _crear_registro(
    habito_id: int, semilla: HabitoSemilla, fecha: date, db: Session
) -> None:
    registro = RegistroHabito(
        id=0,
        habito_id=habito_id,
        fecha_registro=fecha,
        completado=True,
        valor_medido=semilla.valor_hoy,
        nota=semilla.nota_hoy,
    )
    registro_repository.guardar(registro, db=db)


def _sembrar_habitos(
    usuario: Usuario,
    semillas: tuple[HabitoSemilla, ...],
    categorias: dict[str, Categoria],
    db: Session,
) -> None:
    if habito_repository.listar_por_usuario(usuario.id, db=db):
        return

    hoy = datetime.now(ZoneInfo(usuario.zona_horaria)).date()
    for semilla in semillas:
        habito = habito_repository.guardar(
            Habito(
                id=0,
                usuario_id=usuario.id,
                categoria_id=categorias[semilla.categoria].id,
                nombre=semilla.nombre,
                frecuencia_semanal=semilla.frecuencia_semanal,
            ),
            db=db,
        )
        if semilla.valor_hoy is not None:
            _crear_registro(habito.id, semilla, hoy, db)


def _sembrar(cuentas: tuple[CuentaSemilla, CuentaSemilla], db: Session) -> None:
    cuenta_admin, cuenta_usuario = cuentas
    # Se revisan ambas cuentas antes de escribir en la base de datos
    admin_existente = _buscar_cuenta(cuenta_admin, db)
    usuario_existente = _buscar_cuenta(cuenta_usuario, db)
    admin = admin_existente or _crear_cuenta(cuenta_admin, db)
    usuario = usuario_existente or _crear_cuenta(cuenta_usuario, db)
    categorias = {
        nombre: _obtener_o_crear_categoria(nombre, db) for nombre in CATEGORIAS
    }
    _sembrar_habitos(admin, HABITOS_ADMIN, categorias, db)
    _sembrar_habitos(usuario, HABITOS_USUARIO, categorias, db)


def ejecutar_seeders(
    db: Session | None = None, entorno: Mapping[str, str] | None = None
) -> None:
    cuentas = _leer_cuentas(os.environ if entorno is None else entorno)
    # Una sesión recibida desde fuera la cierra quien la creó
    with SessionLocal() if db is None else nullcontext(db) as sesion:
        _sembrar(cuentas, sesion)


if __name__ == "__main__":
    try:
        ejecutar_seeders()
    except SemillaError as error:
        raise SystemExit(f"Seeder detenido: {error}") from error
    print("Cuentas y datos de demostración listos.")