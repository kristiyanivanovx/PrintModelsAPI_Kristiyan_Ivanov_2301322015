"""Create the initial catalog tables.

Revision ID: 0001_initial
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "designers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(255, collation="NOCASE"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index("ix_designers_id", "designers", ["id"], unique=False)
    op.create_table(
        "categories",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("name_key", sa.String(200), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name_key"),
    )
    op.create_index("ix_categories_id", "categories", ["id"], unique=False)
    op.create_table(
        "materials",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("name_key", sa.String(200), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name_key"),
    )
    op.create_index("ix_materials_id", "materials", ["id"], unique=False)
    op.create_table(
        "print_models",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("name_key", sa.String(320), nullable=False),
        sa.Column("instructions", sa.Text(), nullable=False),
        sa.Column("print_time_minutes", sa.Integer(), nullable=False),
        sa.Column("copies", sa.Integer(), nullable=False),
        sa.Column("designer_id", sa.Integer(), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=True),
        sa.CheckConstraint("print_time_minutes > 0", name="ck_print_time_positive"),
        sa.CheckConstraint("copies > 0", name="ck_copies_positive"),
        sa.ForeignKeyConstraint(["category_id"], ["categories.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["designer_id"], ["designers.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("designer_id", "name_key", name="uq_print_models_designer_name"),
    )
    op.create_index("ix_print_models_id", "print_models", ["id"], unique=False)
    op.create_table(
        "print_model_materials",
        sa.Column("print_model_id", sa.Integer(), nullable=False),
        sa.Column("material_id", sa.Integer(), nullable=False),
        sa.Column("quantity", sa.Float(), nullable=False),
        sa.Column("unit", sa.String(2), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_material_quantity_positive"),
        sa.CheckConstraint("unit IN ('g', 'm', 'ml')", name="ck_material_unit_allowed"),
        sa.ForeignKeyConstraint(["material_id"], ["materials.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["print_model_id"], ["print_models.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("print_model_id", "material_id"),
    )


def downgrade() -> None:
    op.drop_table("print_model_materials")
    op.drop_index("ix_print_models_id", table_name="print_models")
    op.drop_table("print_models")
    op.drop_index("ix_materials_id", table_name="materials")
    op.drop_table("materials")
    op.drop_index("ix_categories_id", table_name="categories")
    op.drop_table("categories")
    op.drop_index("ix_designers_id", table_name="designers")
    op.drop_table("designers")
