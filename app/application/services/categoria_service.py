from sqlalchemy.orm import Session

from app.domain.categoria import Categoria
from app.domain.exceptions import ConflictoError, RecursoNoEncontradoError, ReglaNegocioError
from app.infrastructure.repositories import categoria_repository, habito_repository


def listar_categorias(db: Session | None = None) -> list[Categoria]:
    return categoria_repository.listar(db=db)


def obtener_categoria(categoria_id: int, db: Session | None = None) -> Categoria:
    categoria = categoria_repository.obtener(categoria_id, db=db)
    if categoria is None:
        raise RecursoNoEncontradoError(f"No existe una categoría con el ID {categoria_id}.")
    return categoria


def crear_categoria(
    nombre: str,
    descripcion: str,
    orden_prioridad: int = 1,
    db: Session | None = None,
) -> Categoria:
    categoria_existente = categoria_repository.obtener_por_nombre(nombre, db=db)
    if categoria_existente is not None:
        raise ConflictoError(f"Ya existe una categoría con el nombre '{nombre}'.")

    categoria = Categoria(
        id=0,
        nombre=nombre,
        descripcion=descripcion,
        activa=True,
        orden_prioridad=orden_prioridad,
    )
    return categoria_repository.guardar(categoria, db=db)


def actualizar_categoria(
    categoria_id: int,
    *,
    campos_modificados: set[str],
    nombre: str | None = None,
    descripcion: str | None = None,
    activa: bool | None = None,
    orden_prioridad: int | None = None,
    db: Session | None = None,
) -> Categoria:
    categoria = categoria_repository.obtener(categoria_id, db=db)
    if categoria is None:
        raise RecursoNoEncontradoError(f"No existe una categoría con el ID {categoria_id}.")

    if "nombre" in campos_modificados and nombre is not None:
        otra_categoria = categoria_repository.obtener_por_nombre(nombre, db=db)
        if otra_categoria is not None and otra_categoria.id != categoria_id:
            raise ConflictoError(f"Ya existe otra categoría con el nombre '{nombre}'.")
        categoria.nombre = nombre

    if "descripcion" in campos_modificados and descripcion is not None:
        categoria.descripcion = descripcion

    if "activa" in campos_modificados and activa is not None:
        if activa:
            categoria.activar()
        else:
            categoria.desactivar()

    if "orden_prioridad" in campos_modificados and orden_prioridad is not None:
        categoria.orden_prioridad = orden_prioridad

    categoria_repository.actualizar(categoria_id, categoria, db=db)
    return categoria


def eliminar_categoria(categoria_id: int, db: Session | None = None) -> None:
    categoria = categoria_repository.obtener(categoria_id, db=db)
    if categoria is None:
        raise RecursoNoEncontradoError(f"No existe una categoría con el ID {categoria_id}.")

    if habito_repository.existe_por_categoria(categoria_id, db=db):
        raise ReglaNegocioError("No se puede eliminar la categoría porque tiene hábitos asociados.")

    categoria_repository.eliminar(categoria_id, db=db)


def activar_categoria(categoria_id: int, db: Session | None = None) -> Categoria:
    categoria = categoria_repository.obtener(categoria_id, db=db)
    if categoria is None:
        raise RecursoNoEncontradoError(f"No existe una categoría con el ID {categoria_id}.")
    categoria.activar()
    return categoria_repository.actualizar(categoria_id, categoria, db=db)
