from pydantic import BaseModel, model_validator, ValidationError
from typing import Optional
from enum import Enum
from .models import SubmittalType


class SubmittalCreateRequest(BaseModel):
    moduleId: int
    requirement_no: int
    title: str
    type: SubmittalType
    text: Optional[str] = None
    link: Optional[str] = None
    file: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values):
        required_fields = ["moduleId", "requirement_no", "title", "type"]
        for field in required_fields:
            if not values.get(field):
                raise ValueError(f"{field} field is required")

        # Validate type is a valid enum
        sub_type = values.get("type")
        if not isinstance(sub_type, SubmittalType):
            try:
                sub_type = SubmittalType(sub_type)
                values["type"] = sub_type
            except Exception:
                raise ValueError(
                    f"Invalid type value: {values.get('type')}. Must be one of: {[e.value for e in SubmittalType]}"
                )

        # Validate requirement_no is positive
        req_no = values.get("requirement_no")
        if req_no is not None and req_no <= 0:
            raise ValueError("Requirement number must be a positive integer")

        return values


class SubmittalCreateResponse(BaseModel):
    id: int
    moduleId: int
    requirement_no: int
    title: str
    type: SubmittalType
    text: Optional[str] = None
    link: Optional[str] = None
    file: Optional[str] = None

    class Config:
        orm_mode = True


class SubmittalGetResponse(SubmittalCreateResponse):
    pass


class SubmittalUpdateRequest(BaseModel):
    requirement_no: Optional[int] = None
    title: Optional[str] = None
    type: Optional[SubmittalType] = None
    text: Optional[str] = None
    link: Optional[str] = None
    file: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values):
        # Validate type if provided
        sub_type = values.get("type")
        if sub_type is not None and not isinstance(sub_type, SubmittalType):
            try:
                sub_type = SubmittalType(sub_type)
                values["type"] = sub_type
            except Exception:
                raise ValueError(
                    f"Invalid type value: {values.get('type')}. Must be one of: {[e.value for e in SubmittalType]}"
                )

        # Validate requirement_no is positive if provided
        req_no = values.get("requirement_no")
        if req_no is not None and req_no <= 0:
            raise ValueError("Requirement number must be a positive integer")

        return values
