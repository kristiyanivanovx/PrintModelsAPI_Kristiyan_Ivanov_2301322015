from typing import Optional

from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Designer(Base):
    __tablename__ = "designers"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255, collation="NOCASE"), nullable=False, unique=True)
    models: Mapped[list["PrintModel"]] = relationship(back_populates="designer", passive_deletes=True)


class Category(Base):
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    name_key: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    models: Mapped[list["PrintModel"]] = relationship(back_populates="category", passive_deletes=True)


class Material(Base):
    __tablename__ = "materials"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    name_key: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    model_links: Mapped[list["PrintModelMaterial"]] = relationship(back_populates="material", passive_deletes=True)


class PrintModel(Base):
    __tablename__ = "print_models"
    __table_args__ = (
        UniqueConstraint("designer_id", "name_key", name="uq_print_models_designer_name"),
        CheckConstraint("print_time_minutes > 0", name="ck_print_time_positive"),
        CheckConstraint("copies > 0", name="ck_copies_positive"),
        CheckConstraint("difficulty IN ('easy', 'medium', 'hard')", name="ck_print_difficulty_allowed"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    name_key: Mapped[str] = mapped_column(String(320), nullable=False)
    instructions: Mapped[str] = mapped_column(Text, nullable=False)
    print_time_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    copies: Mapped[int] = mapped_column(Integer, nullable=False)
    difficulty: Mapped[str] = mapped_column(String(10), nullable=False)
    designer_id: Mapped[int] = mapped_column(ForeignKey("designers.id", ondelete="RESTRICT"), nullable=False)
    category_id: Mapped[Optional[int]] = mapped_column(ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)

    designer: Mapped[Designer] = relationship(back_populates="models")
    category: Mapped[Optional[Category]] = relationship(back_populates="models")
    material_links: Mapped[list["PrintModelMaterial"]] = relationship(
        back_populates="print_model", cascade="all, delete-orphan", passive_deletes=True
    )


class PrintModelMaterial(Base):
    __tablename__ = "print_model_materials"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_material_quantity_positive"),
        CheckConstraint("unit IN ('g', 'm', 'ml')", name="ck_material_unit_allowed"),
    )

    print_model_id: Mapped[int] = mapped_column(
        ForeignKey("print_models.id", ondelete="CASCADE"), primary_key=True
    )
    material_id: Mapped[int] = mapped_column(
        ForeignKey("materials.id", ondelete="RESTRICT"), primary_key=True
    )
    quantity: Mapped[float] = mapped_column(nullable=False)
    unit: Mapped[str] = mapped_column(String(2), nullable=False)

    print_model: Mapped[PrintModel] = relationship(back_populates="material_links")
    material: Mapped[Material] = relationship(back_populates="model_links")
