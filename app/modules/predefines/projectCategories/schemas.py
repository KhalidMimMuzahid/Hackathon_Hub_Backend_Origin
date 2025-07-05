from pydantic import BaseModel, Field


class ProjectCategoryCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)

class ProjectCategoryCreateResponse(BaseModel):
    id: int
    title: str
    class Config:
        orm_mode = True
        extra = "ignore"




class ProjectCategoryListResponse(ProjectCategoryCreateResponse):
    # extra_field: str  # Add extra fields if needed
    pass



