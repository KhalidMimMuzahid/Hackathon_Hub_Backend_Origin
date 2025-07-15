from pydantic import BaseModel, model_validator
from typing import Optional
from enum import Enum
from datetime import datetime
from app.exceptions.models import CustomError


class ModuleCategoryEnum(Enum):
    standard = "standard"
    quiz = "quiz"
    polls = "polls"


class ModuleCreateRequest(BaseModel):
    projectId: int
    title: str
    description: Optional[str] = None
    category: ModuleCategoryEnum
    points: int
    published_on: Optional[datetime] = None
    expired_on: Optional[datetime] = None
    module_no: int
    has_locked: bool = False
    message_to_show_after_completion: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values):
        # Handle empty string datetime fields - convert to None
        datetime_fields = ["published_on", "expired_on"]
        for field in datetime_fields:
            if field in values and values[field] == "":
                values[field] = None

        required_fields = ["projectId", "title", "category", "points", "module_no"]
        for field in required_fields:
            if not values.get(field):
                raise CustomError(status_code=422, message=f"{field} field is required")

        # Validate category is a valid enum
        category = values.get("category")
        if not isinstance(category, ModuleCategoryEnum):
            try:
                category = ModuleCategoryEnum(category)
                values["category"] = category
            except Exception:
                raise CustomError(
                    status_code=422,
                    message=f"Invalid category value: {values.get('category')}. Must be one of: {[e.value for e in ModuleCategoryEnum]}"
                )

        # Validate points is positive
        points = values.get("points")
        if points is not None and points <= 0:
            raise CustomError(status_code=422, message="Points must be a positive integer")

        # Validate module_no is positive
        module_no = values.get("module_no")
        if module_no is not None and module_no <= 0:
            raise CustomError(status_code=422, message="Module number must be a positive integer")

        return values


class ModuleCreateResponse(BaseModel):
    id: int
    projectId: int
    title: str
    description: Optional[str] = None
    photo_url: Optional[str] = None
    category: ModuleCategoryEnum
    points: int
    published_on: Optional[datetime] = None
    expired_on: Optional[datetime] = None
    module_no: int
    has_locked: bool
    message_to_show_after_completion: Optional[str] = None
    createdAt: datetime
    updatedAt: Optional[datetime] = None

    class Config:
        orm_mode = True


class ModuleGetResponse(ModuleCreateResponse):
    pass


class ModuleUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[ModuleCategoryEnum] = None
    points: Optional[int] = None
    published_on: Optional[datetime] = None
    expired_on: Optional[datetime] = None
    module_no: Optional[int] = None
    has_locked: Optional[bool] = None
    message_to_show_after_completion: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values):
        # Handle empty string datetime fields - convert to None
        datetime_fields = ["published_on", "expired_on"]
        for field in datetime_fields:
            if field in values and values[field] == "":
                values[field] = None

        # Validate category if provided
        category = values.get("category")
        if category is not None and not isinstance(category, ModuleCategoryEnum):
            try:
                category = ModuleCategoryEnum(category)
                values["category"] = category
            except Exception:
                raise CustomError(
                    status_code=422,
                    message=f"Invalid category value: {values.get('category')}. Must be one of: {[e.value for e in ModuleCategoryEnum]}"
                )

        # Validate points is positive if provided
        points = values.get("points")
        if points is not None and points <= 0:
            raise CustomError(status_code=422, message="Points must be a positive integer")

        # Validate module_no is positive if provided
        module_no = values.get("module_no")
        if module_no is not None and module_no <= 0:
            raise CustomError(status_code=422, message="Module number must be a positive integer")

        return values
