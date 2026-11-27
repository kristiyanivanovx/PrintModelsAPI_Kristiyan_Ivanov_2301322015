from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.db.session import get_db
from app.models import Category, Designer, Material, PrintModel, PrintModelMaterial
from app.schemas.catalog import (
    DesignerCreate, DesignerRead, DesignerUpdate, MaterialQuantityInput,
    MaterialQuantityRead, NamedCreate, NamedRead, NamedUpdate,
    PrintModelCreate, PrintModelDetail, PrintModelRead, PrintModelScaled, PrintModelUpdate,
)

router = APIRouter()


def commit_or_conflict(db: Session, message: str = "The record violates a uniqueness constraint.") -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail=message) from exc


def get_or_404(db: Session, model, resource_id: int, label: str):
    resource = db.get(model, resource_id)
    if resource is None:
        raise HTTPException(status_code=404, detail=f"{label} was not found.")
    return resource


def build_model_detail(db: Session, print_model: PrintModel) -> PrintModelDetail:
    links = db.scalars(
        select(PrintModelMaterial)
        .options(selectinload(PrintModelMaterial.material))
        .where(PrintModelMaterial.print_model_id == print_model.id)
        .order_by(PrintModelMaterial.material_id)
    ).all()
    materials = [
        MaterialQuantityRead(
            material_id=link.material_id,
            material_name=link.material.name,
            quantity=link.quantity,
            unit=link.unit,
        )
        for link in links
    ]
    base = PrintModelRead.model_validate(print_model)
    return PrintModelDetail(**base.model_dump(), materials=materials)


# Designers
@router.post("/designers", response_model=DesignerRead, status_code=201, tags=["Designers"])
def create_designer(payload: DesignerCreate, db: Session = Depends(get_db)):
    designer = Designer(**payload.model_dump())
    db.add(designer)
    commit_or_conflict(db, "The email address is already in use.")
    db.refresh(designer)
    return designer


@router.get("/designers", response_model=list[DesignerRead], tags=["Designers"])
def list_designers(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db)):
    return db.scalars(select(Designer).order_by(Designer.id).offset(skip).limit(limit)).all()


@router.get("/designers/{designer_id}", response_model=DesignerRead, tags=["Designers"])
def read_designer(designer_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Designer, designer_id, "Designer")


@router.patch("/designers/{designer_id}", response_model=DesignerRead, tags=["Designers"])
def update_designer(designer_id: int, payload: DesignerUpdate, db: Session = Depends(get_db)):
    designer = get_or_404(db, Designer, designer_id, "Designer")
    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(designer, key, value)
    commit_or_conflict(db, "The email address is already in use.")
    db.refresh(designer)
    return designer


@router.delete("/designers/{designer_id}", status_code=204, tags=["Designers"])
def delete_designer(designer_id: int, db: Session = Depends(get_db)):
    designer = get_or_404(db, Designer, designer_id, "Designer")
    if db.scalar(select(PrintModel.id).where(PrintModel.designer_id == designer_id).limit(1)) is not None:
        raise HTTPException(status_code=409, detail="The designer has models and cannot be deleted.")
    db.delete(designer)
    commit_or_conflict(db)
    return Response(status_code=204)


@router.get("/designers/{designer_id}/models", response_model=list[PrintModelRead], tags=["Designers"])
def designer_models(designer_id: int, db: Session = Depends(get_db)):
    get_or_404(db, Designer, designer_id, "Designer")
    return db.scalars(select(PrintModel).where(PrintModel.designer_id == designer_id).order_by(PrintModel.id)).all()


# Categories and materials share CRUD behavior but have separate explicit routes.
@router.post("/categories", response_model=NamedRead, status_code=201, tags=["Categories"])
def create_category(payload: NamedCreate, db: Session = Depends(get_db)):
    item = Category(**payload.model_dump(), name_key=payload.name.casefold())
    db.add(item)
    commit_or_conflict(db, "A category with this name already exists.")
    db.refresh(item)
    return item


@router.get("/categories", response_model=list[NamedRead], tags=["Categories"])
def list_categories(db: Session = Depends(get_db)):
    return db.scalars(select(Category).order_by(Category.id)).all()


@router.get("/categories/{category_id}", response_model=NamedRead, tags=["Categories"])
def read_category(category_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Category, category_id, "Category")


@router.patch("/categories/{category_id}", response_model=NamedRead, tags=["Categories"])
def update_category(category_id: int, payload: NamedUpdate, db: Session = Depends(get_db)):
    item = get_or_404(db, Category, category_id, "Category")
    if payload.name is not None:
        item.name = payload.name
        item.name_key = payload.name.casefold()
    commit_or_conflict(db, "A category with this name already exists.")
    db.refresh(item)
    return item


@router.delete("/categories/{category_id}", status_code=204, tags=["Categories"])
def delete_category(category_id: int, db: Session = Depends(get_db)):
    item = get_or_404(db, Category, category_id, "Category")
    db.delete(item)
    commit_or_conflict(db)
    return Response(status_code=204)


@router.post("/materials", response_model=NamedRead, status_code=201, tags=["Materials"])
def create_material(payload: NamedCreate, db: Session = Depends(get_db)):
    item = Material(**payload.model_dump(), name_key=payload.name.casefold())
    db.add(item)
    commit_or_conflict(db, "A material with this name already exists.")
    db.refresh(item)
    return item


@router.get("/materials", response_model=list[NamedRead], tags=["Materials"])
def list_materials(db: Session = Depends(get_db)):
    return db.scalars(select(Material).order_by(Material.id)).all()


@router.get("/materials/{material_id}", response_model=NamedRead, tags=["Materials"])
def read_material(material_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Material, material_id, "Material")


@router.patch("/materials/{material_id}", response_model=NamedRead, tags=["Materials"])
def update_material(material_id: int, payload: NamedUpdate, db: Session = Depends(get_db)):
    item = get_or_404(db, Material, material_id, "Material")
    if payload.name is not None:
        item.name = payload.name
        item.name_key = payload.name.casefold()
    commit_or_conflict(db, "A material with this name already exists.")
    db.refresh(item)
    return item


@router.delete("/materials/{material_id}", status_code=204, tags=["Materials"])
def delete_material(material_id: int, db: Session = Depends(get_db)):
    item = get_or_404(db, Material, material_id, "Material")
    if db.scalar(select(PrintModelMaterial.print_model_id).where(PrintModelMaterial.material_id == material_id).limit(1)) is not None:
        raise HTTPException(status_code=409, detail="The material is used by a model and cannot be deleted.")
    db.delete(item)
    commit_or_conflict(db)
    return Response(status_code=204)


# Print models
@router.post("/models", response_model=PrintModelDetail, status_code=201, tags=["Print models"])
def create_print_model(payload: PrintModelCreate, db: Session = Depends(get_db)):
    get_or_404(db, Designer, payload.designer_id, "Designer")
    if payload.category_id is not None:
        get_or_404(db, Category, payload.category_id, "Category")
    item_data = payload.model_dump()
    item_data["name_key"] = payload.name.casefold()
    item = PrintModel(**item_data)
    db.add(item)
    commit_or_conflict(db, "This designer already has a model with the same name.")
    db.refresh(item)
    return build_model_detail(db, item)


@router.get("/models", response_model=list[PrintModelRead], tags=["Print models"])
def list_print_models(
    name: str | None = Query(default=None, min_length=1),
    category_id: int | None = Query(default=None, gt=0),
    max_print_time: int | None = Query(default=None, gt=0),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    statement = select(PrintModel)
    if name is not None:
        normalized_name = name.strip().casefold()
        if not normalized_name:
            raise HTTPException(status_code=422, detail="The name query parameter cannot contain only whitespace.")
        statement = statement.where(PrintModel.name_key.contains(normalized_name))
    if category_id is not None:
        statement = statement.where(PrintModel.category_id == category_id)
    if max_print_time is not None:
        statement = statement.where(PrintModel.print_time_minutes <= max_print_time)
    return db.scalars(statement.order_by(PrintModel.id).offset(skip).limit(limit)).all()


@router.get("/models/{print_model_id}", response_model=PrintModelDetail, tags=["Print models"])
def read_print_model(print_model_id: int, db: Session = Depends(get_db)):
    item = get_or_404(db, PrintModel, print_model_id, "Print model")
    return build_model_detail(db, item)


@router.patch("/models/{print_model_id}", response_model=PrintModelDetail, tags=["Print models"])
def update_print_model(print_model_id: int, payload: PrintModelUpdate, db: Session = Depends(get_db)):
    item = get_or_404(db, PrintModel, print_model_id, "Print model")
    changes = payload.model_dump(exclude_unset=True)
    if "designer_id" in changes:
        get_or_404(db, Designer, changes["designer_id"], "Designer")
    if changes.get("category_id") is not None:
        get_or_404(db, Category, changes["category_id"], "Category")
    for key, value in changes.items():
        setattr(item, key, value.value if hasattr(value, "value") else value)
    if "name" in changes:
        item.name_key = changes["name"].casefold()
    commit_or_conflict(db, "This designer already has a model with the same name.")
    db.refresh(item)
    return build_model_detail(db, item)


@router.delete("/models/{print_model_id}", status_code=204, tags=["Print models"])
def delete_print_model(print_model_id: int, db: Session = Depends(get_db)):
    item = get_or_404(db, PrintModel, print_model_id, "Print model")
    db.delete(item)
    commit_or_conflict(db)
    return Response(status_code=204)


@router.get("/models/{print_model_id}/materials", response_model=list[MaterialQuantityRead], tags=["Model materials"])
def list_model_materials(print_model_id: int, db: Session = Depends(get_db)):
    item = get_or_404(db, PrintModel, print_model_id, "Print model")
    return build_model_detail(db, item).materials


@router.post("/models/{print_model_id}/materials/{material_id}", response_model=MaterialQuantityRead, status_code=201, tags=["Model materials"])
def attach_material(print_model_id: int, material_id: int, payload: MaterialQuantityInput, db: Session = Depends(get_db)):
    get_or_404(db, PrintModel, print_model_id, "Print model")
    material = get_or_404(db, Material, material_id, "Material")
    if db.get(PrintModelMaterial, (print_model_id, material_id)) is not None:
        raise HTTPException(status_code=409, detail="The material is already attached to this model.")
    link = PrintModelMaterial(print_model_id=print_model_id, material_id=material_id, **payload.model_dump())
    db.add(link)
    commit_or_conflict(db, "The material is already attached to this model.")
    return MaterialQuantityRead(material_id=material.id, material_name=material.name, **payload.model_dump())


@router.patch("/models/{print_model_id}/materials/{material_id}", response_model=MaterialQuantityRead, tags=["Model materials"])
def update_model_material(print_model_id: int, material_id: int, payload: MaterialQuantityInput, db: Session = Depends(get_db)):
    get_or_404(db, PrintModel, print_model_id, "Print model")
    link = db.get(PrintModelMaterial, (print_model_id, material_id))
    if link is None:
        raise HTTPException(status_code=404, detail="The material is not attached to this model.")
    link.quantity = payload.quantity
    link.unit = payload.unit
    db.commit()
    return MaterialQuantityRead(material_id=material_id, material_name=link.material.name, quantity=link.quantity, unit=link.unit)


@router.delete("/models/{print_model_id}/materials/{material_id}", status_code=204, tags=["Model materials"])
def detach_material(print_model_id: int, material_id: int, db: Session = Depends(get_db)):
    get_or_404(db, PrintModel, print_model_id, "Print model")
    link = db.get(PrintModelMaterial, (print_model_id, material_id))
    if link is None:
        raise HTTPException(status_code=404, detail="The material is not attached to this model.")
    db.delete(link)
    db.commit()
    return Response(status_code=204)


@router.get("/models/{print_model_id}/scaled", response_model=PrintModelScaled, tags=["Print models"])
def scaled_print_model(
    print_model_id: int,
    copies: int = Query(..., gt=0, le=settings.max_copies),
    db: Session = Depends(get_db),
):
    item = get_or_404(db, PrintModel, print_model_id, "Print model")
    detail = build_model_detail(db, item)
    ratio = copies / item.copies
    materials = [material.model_copy(update={"quantity": material.quantity * ratio}) for material in detail.materials]
    return PrintModelScaled(**detail.model_dump(exclude={"materials"}), materials=materials, requested_copies=copies)
