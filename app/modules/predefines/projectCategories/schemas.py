from pydantic import BaseModel, Field

from pydantic import BaseModel, field_validator, Field, model_validator
from app.exceptions.models import CustomError
# class ProjectCategoryCreateRequest(BaseModel):
#     title: str
#     @model_validator(mode="before")
#     @classmethod
#     def validate_required_fields(cls, values):
#         if "title" not in values or not str(values.get("title", "")).strip():
#             raise CustomError(status_code=422, message="title field is required")
#         return values
#     @field_validator("title")
#     @classmethod
#     def validate_title(cls, v: str) -> str:
#         v=v.strip().lower()
#         if " " in v:
#             raise ValueError("Title must not contain any spaces")
#         return v
class ProjectCategoryCreateRequest(BaseModel):
    title: str
    @model_validator(mode="before")
    @classmethod
    def validate_required_fields(cls, values):
        if "title" not in values or not str(values.get("title", "")):
            raise CustomError(status_code=422, message="title field is required")
        return values
    
    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        v = v.strip().lower()
        if not v:
            raise CustomError(status_code=422, message="title can not be empty")
        if " " in v:
            raise CustomError(status_code=422, message="Title must not contain any spaces")
        return v

class ProjectCategoryCreateResponse(BaseModel):
    id: int
    title: str
    class Config:
        orm_mode = True
        extra = "ignore"




class ProjectCategoryListResponse(ProjectCategoryCreateResponse):
    # extra_field: str  # Add extra fields if needed
    pass



