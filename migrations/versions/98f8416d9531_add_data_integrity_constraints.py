"""add data integrity constraints

Revision ID: 98f8416d9531
Revises: 9b3e6d1a4c58
Create Date: 2026-11-29 19:52:27.104070+00:00

"""
import unicodedata

from alembic import op
import sqlalchemy as sa



revision = '98f8416d9531'
down_revision = '9b3e6d1a4c58'
branch_labels = None
depends_on = None

TABLAS = (
    "usuarios",
    "categorias",
    "habitos",
    "registros_habito",
    "refresh_tokens",
    "password_reset_tokens",
)


def _clave(nombre: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", nombre).casefold().split())


def _es_sqlite() -> bool:
    return op.get_bind().dialect.name == "sqlite"


def _batch(tabla: str, autoincrement: bool):
    if _es_sqlite():
        return op.batch_alter_table(
            tabla,
            recreate="always",
            table_kwargs={"sqlite_autoincrement": autoincrement},
        )
    return op.batch_alter_table(tabla)


def _verificar_sin_duplicados(bind) -> None:
    problemas = []
    for tabla, columnas in (
        ("habitos", "usuario_id, nombre"),
        ("registros_habito", "habito_id, fecha_registro"),
    ):
        filas = bind.execute(
            sa.text(
                f"SELECT {columnas}, COUNT(*) FROM {tabla} "
                f"GROUP BY {columnas} HAVING COUNT(*) > 1"
            )
        ).fetchall()
        problemas += [f"{tabla} ({columnas}) = {tuple(f[:-1])}" for f in filas]

    vistas: dict[str, int] = {}
    for id_, nombre in bind.execute(sa.text("SELECT id, nombre FROM categorias")):
        clave = _clave(nombre)
        if clave in vistas:
            problemas.append(f"categorias: id {vistas[clave]} e id {id_} ('{nombre}')")
        vistas[clave] = id_

    if problemas:
        raise RuntimeError(
            "Hay duplicados que impiden crear las restricciones únicas. "
            "Corrígelos antes de migrar:\n- " + "\n- ".join(problemas)
        )

def upgrade() -> None:
    bind = op.get_bind()
    _verificar_sin_duplicados(bind)

    op.add_column(
        "categorias", sa.Column("nombre_normalizado", sa.String(length=120), nullable=True)
    )
    for id_, nombre in bind.execute(sa.text("SELECT id, nombre FROM categorias")).fetchall():
        bind.execute(
            sa.text("UPDATE categorias SET nombre_normalizado = :clave WHERE id = :id"),
            {"clave": _clave(nombre), "id": id_},
        )

    for tabla in TABLAS:
        with _batch(tabla, autoincrement=True) as batch:
            if tabla == "categorias":
                batch.alter_column(
                    "nombre_normalizado", existing_type=sa.String(length=120), nullable=False
                )
                batch.create_unique_constraint(
                    "uq_categorias_nombre_normalizado", ["nombre_normalizado"]
                )
            elif tabla == "habitos":
                batch.create_unique_constraint(
                    "uq_habitos_usuario_nombre", ["usuario_id", "nombre"]
                )
            elif tabla == "registros_habito":
                batch.create_unique_constraint(
                    "uq_registros_habito_fecha", ["habito_id", "fecha_registro"]
                )


def downgrade() -> None:
    for tabla in reversed(TABLAS):
        with _batch(tabla, autoincrement=False) as batch:
            if tabla == "categorias":
                batch.drop_constraint("uq_categorias_nombre_normalizado", type_="unique")
                batch.drop_column("nombre_normalizado")
            elif tabla == "habitos":
                batch.drop_constraint("uq_habitos_usuario_nombre", type_="unique")
            elif tabla == "registros_habito":
                batch.drop_constraint("uq_registros_habito_fecha", type_="unique")