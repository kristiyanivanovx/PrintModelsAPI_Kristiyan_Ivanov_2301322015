from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


def clean_text(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("The field must not be empty or contain only whitespace.")
    return value


class DesignerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        return clean_text(value)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class DesignerUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    email: Optional[EmailStr] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: Optional[str]) -> Optional[str]:
        return clean_text(value) if value is not None else None

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: Optional[EmailStr]) -> Optional[str]:
        return str(value).strip().lower() if value is not None else None


class DesignerRead(ORMModel):
    id: int
    name: str
    email: EmailStr


class NamedCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        return clean_text(value)


class NamedUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: Optional[str]) -> Optional[str]:
        return clean_text(value) if value is not None else None


class NamedRead(ORMModel):
    id: int
    name: str


class Difficulty(str, Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"


class PrintModelCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    instructions: str = Field(min_length=1)
    print_time_minutes: int = Field(gt=0)
    copies: int = Field(gt=0)
    difficulty: Difficulty
    designer_id: int = Field(gt=0)
    category_id: Optional[int] = Field(default=None, gt=0)

    @field_validator("name", "instructions")
    @classmethod
    def validate_text(cls, value: str) -> str:
        return clean_text(value)


class PrintModelUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=160)
    instructions: Optional[str] = Field(default=None, min_length=1)
    print_time_minutes: Optional[int] = Field(default=None, gt=0)
    copies: Optional[int] = Field(default=None, gt=0)
    difficulty: Optional[Difficulty] = None
    designer_id: Optional[int] = Field(default=None, gt=0)
    category_id: Optional[int] = Field(default=None, gt=0)

    @field_validator("name", "instructions")
    @classmethod
    def validate_text(cls, value: Optional[str]) -> Optional[str]:
        return clean_text(value) if value is not None else None


class MaterialQuantityInput(BaseModel):
    quantity: float = Field(gt=0)
    unit: str

    @field_validator("unit")
    @classmethod
    def validate_unit(cls, value: str) -> str:
        value = value.strip().lower()
        if value not in {"g", "m", "ml"}:
            raise ValueError("The unit must be g, m, or ml.")
        return value


class MaterialQuantityRead(ORMModel):
    material_id: int
    material_name: str
    quantity: float
    unit: str


class PrintModelRead(ORMModel):
    id: int
    name: str
    instructions: str
    print_time_minutes: int
    copies: int
    difficulty: Difficulty
    designer_id: int
    category_id: Optional[int]


class PrintModelDetail(PrintModelRead):
    materials: list[MaterialQuantityRead]


class PrintModelScaled(PrintModelDetail):
    requested_copies: int
