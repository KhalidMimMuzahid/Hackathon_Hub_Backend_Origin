from pydantic import BaseModel, model_validator
from typing import Optional
from enum import Enum
from app.exceptions.models import CustomError


class SubmittalTypeEnum(Enum):
    text = "text"
    link = "link"
    file = "file"


class SubmittalCreateRequest(BaseModel):
    moduleId: int
    requirement_no: int
    title: str
    type: SubmittalTypeEnum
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
        sub_type = values.get("type")
        if not isinstance(sub_type, SubmittalTypeEnum):
            try:
                sub_type = SubmittalTypeEnum(sub_type)
                values["type"] = sub_type
            except Exception:
                raise CustomError(
                    status_code=422,
                    message=f"Invalid type value: {values.get('type')}. Must be one of: {[e.value for e in SubmittalTypeEnum]}"
                )
        
        # Validate requirement_no is positive
        req_no = values.get("requirement_no")
        if req_no is not None and req_no <= 0:
            raise CustomError(status_code=422, message="Requirement number must be a positive integer")
        
        return values


class SubmittalCreateResponse(BaseModel):
    id: int
    moduleId: int
    requirement_no: int
    title: str
    type: SubmittalTypeEnum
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
    type: Optional[SubmittalTypeEnum] = None
    text: Optional[str] = None
    link: Optional[str] = None
    file: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values):
        # Validate type if provided
        sub_type = values.get("type")
        if sub_type is not None and not isinstance(sub_type, SubmittalTypeEnum):
            try:
                sub_type = SubmittalTypeEnum(sub_type)
                values["type"] = sub_type
            except Exception:
                raise CustomError(
                    status_code=422,
                    message=f"Invalid type value: {values.get('type')}. Must be one of: {[e.value for e in SubmittalTypeEnum]}"
                )
        
        # Validate requirement_no is positive if provided
        req_no = values.get("requirement_no")
        if req_no is not None and req_no <= 0:
            raise CustomError(status_code=422, message="Requirement number must be a positive integer")
        
        return values
