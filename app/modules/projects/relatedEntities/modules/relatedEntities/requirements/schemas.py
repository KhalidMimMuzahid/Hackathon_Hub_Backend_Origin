from pydantic import BaseModel, model_validator, ValidationError
from typing import Optional
from enum import Enum
from .models import RequirementType


class RequirementCreateRequest(BaseModel):
    moduleId: int
    requirement_no: int
    title: str
    type: RequirementType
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
        req_type = values.get("type")
        if not isinstance(req_type, RequirementType):
            try:
                req_type = RequirementType(req_type)
                values["type"] = req_type
            except Exception:
                raise ValueError(
                    f"Invalid type value: {values.get('type')}. Must be one of: {[e.value for e in RequirementType]}"
                )

        # Validate requirement_no is positive
        req_no = values.get("requirement_no")
        if req_no is not None and req_no <= 0:
            raise ValueError("Requirement number must be a positive integer")

        return values


class RequirementCreateResponse(BaseModel):
    id: int
    moduleId: int
    requirement_no: int
    title: str
    type: RequirementType
    text: Optional[str] = None
    link: Optional[str] = None
    file: Optional[str] = None

    class Config:
        orm_mode = True


class RequirementGetResponse(RequirementCreateResponse):
    pass


class RequirementUpdateRequest(BaseModel):
    requirement_no: Optional[int] = None
    title: Optional[str] = None
    type: Optional[RequirementType] = None
    text: Optional[str] = None
    link: Optional[str] = None
    file: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values):
        # Validate type if provided
        req_type = values.get("type")
        if req_type is not None and not isinstance(req_type, RequirementType):
            try:
                req_type = RequirementType(req_type)
                values["type"] = req_type
            except Exception:
                raise ValueError(
                    f"Invalid type value: {values.get('type')}. Must be one of: {[e.value for e in RequirementType]}"
                )

        # Validate requirement_no is positive if provided
        req_no = values.get("requirement_no")
        if req_no is not None and req_no <= 0:
            raise ValueError("Requirement number must be a positive integer")

        return values
