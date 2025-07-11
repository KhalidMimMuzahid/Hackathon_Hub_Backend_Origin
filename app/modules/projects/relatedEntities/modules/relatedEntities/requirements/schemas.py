from pydantic import BaseModel, model_validator
from typing import Optional
from enum import Enum
from app.exceptions.models import CustomError


class RequirementTypeEnum(Enum):
    text = "text"
    link = "link"
    file = "file"


class RequirementCreateRequest(BaseModel):
    moduleId: int
    requirement_no: int
    title: str
    type: RequirementTypeEnum
    text: Optional[str] = None
    link: Optional[str] = None
    file: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values):
        required_fields = ["moduleId", "requirement_no", "title", "type"]
        for field in required_fields:
            if not values.get(field):
                raise CustomError(status_code=422, message=f"{field} field is required")
        
        # Validate type is a valid enum
        req_type = values.get("type")
        if not isinstance(req_type, RequirementTypeEnum):
            try:
                req_type = RequirementTypeEnum(req_type)
                values["type"] = req_type
            except Exception:
                raise CustomError(
                    status_code=422,
                    message=f"Invalid type value: {values.get('type')}. Must be one of: {[e.value for e in RequirementTypeEnum]}"
                )
        
        # Validate requirement_no is positive
        req_no = values.get("requirement_no")
        if req_no is not None and req_no <= 0:
            raise CustomError(status_code=422, message="Requirement number must be a positive integer")
        
        return values


class RequirementCreateResponse(BaseModel):
    id: int
    moduleId: int
    requirement_no: int
    title: str
    type: RequirementTypeEnum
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
    type: Optional[RequirementTypeEnum] = None
    text: Optional[str] = None
    link: Optional[str] = None
    file: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values):
        # Validate type if provided
        req_type = values.get("type")
        if req_type is not None and not isinstance(req_type, RequirementTypeEnum):
            try:
                req_type = RequirementTypeEnum(req_type)
                values["type"] = req_type
            except Exception:
                raise CustomError(
                    status_code=422,
                    message=f"Invalid type value: {values.get('type')}. Must be one of: {[e.value for e in RequirementTypeEnum]}"
                )
        
        # Validate requirement_no is positive if provided
        req_no = values.get("requirement_no")
        if req_no is not None and req_no <= 0:
            raise CustomError(status_code=422, message="Requirement number must be a positive integer")
        
        return values
