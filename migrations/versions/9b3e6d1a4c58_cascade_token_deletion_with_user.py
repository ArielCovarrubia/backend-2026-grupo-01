"""cascade token deletion with user

Revision ID: 9b3e6d1a4c58
Revises: 7c1f4a2b9d3e
"""

from alembic import op

revision = "9b3e6d1a4c58"
down_revision = "7c1f4a2b9d3e"
branch_labels = None
depends_on = None

TABLAS_DE_TOKENS = ("refresh_tokens", "password_reset_tokens")

CONVENCION_FK = {"fk": "%(table_name)s_%(column_0_name)s_fkey"}


def _recrear_claves_foraneas(ondelete: str | None) -> None:
    for tabla in TABLAS_DE_TOKENS:
        nombre = f"{tabla}_usuario_id_fkey"
        with op.batch_alter_table(tabla, naming_convention=CONVENCION_FK) as batch:
            batch.drop_constraint(nombre, type_="foreignkey")
            batch.create_foreign_key(
                nombre, "usuarios", ["usuario_id"], ["id"], ondelete=ondelete
            )


def upgrade() -> None:
    _recrear_claves_foraneas(ondelete="CASCADE")


def downgrade() -> None:
    _recrear_claves_foraneas(ondelete=None)