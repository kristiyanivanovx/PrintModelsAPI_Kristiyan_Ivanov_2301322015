"""Add required print difficulty.

Revision ID: 0002_difficulty
Revises: 0001_initial
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_difficulty"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "print_models",
        sa.Column("difficulty", sa.String(length=10), nullable=False, server_default="medium"),
    )
    with op.batch_alter_table("print_models", recreate="always") as batch_op:
        batch_op.alter_column(
            "difficulty",
            existing_type=sa.String(length=10),
            existing_nullable=False,
            server_default=None,
        )
        batch_op.create_check_constraint(
            "ck_print_difficulty_allowed", "difficulty IN ('easy', 'medium', 'hard')"
        )


def downgrade() -> None:
    with op.batch_alter_table("print_models") as batch_op:
        batch_op.drop_constraint("ck_print_difficulty_allowed", type_="check")
        batch_op.drop_column("difficulty")
