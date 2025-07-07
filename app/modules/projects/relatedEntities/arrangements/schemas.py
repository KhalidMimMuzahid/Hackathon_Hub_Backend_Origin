from datetime import datetime, timezone
from pydantic import BaseModel, model_validator, field_validator
from typing import Optional
from app.exceptions.models import CustomError



class ArrangementCreateRequest(BaseModel):
    projectId: int
    eventStartsOn: Optional[datetime] = None
    eventEndsOn: Optional[datetime] = None
    eventLocation: Optional[str] = None
    latitude: Optional[int] = None
    longitude: Optional[int] = None
    publishedOn: Optional[datetime] = None
    expiredOn: Optional[datetime] = None

    @model_validator(mode="before")
    @classmethod
    def validate_project_id(cls, values):
        if not values.get("projectId"):
            raise CustomError(status_code=422, message="projectId field is required")
        return values

    @field_validator("eventStartsOn")
    @classmethod
    def validate_event_starts_on(cls, v: Optional[datetime]) -> Optional[datetime]:
        if v is not None and v < datetime.now(timezone.utc):
            raise CustomError(status_code=422, message="eventStartsOn must be in the future")
        return v

    @field_validator("eventEndsOn")
    @classmethod
    def validate_event_ends_on(cls, v: Optional[datetime]) -> Optional[datetime]:
        if v is not None and v < datetime.now(timezone.utc):
            raise CustomError(status_code=422, message="eventEndsOn must be in the future")
        return v

    @field_validator("publishedOn")
    @classmethod
    def validate_published_on(cls, v: Optional[datetime]) -> Optional[datetime]:
        if v is not None and v < datetime.now(timezone.utc):
            raise CustomError(status_code=422, message="publishedOn must be in the future")
        return v

    @field_validator("expiredOn")
    @classmethod
    def validate_expired_on(cls, v: Optional[datetime]) -> Optional[datetime]:
        if v is not None and v < datetime.now(timezone.utc):
            raise CustomError(status_code=422, message="expiredOn must be in the future")
        return v

    @field_validator("eventLocation")
    @classmethod
    def validate_event_location(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) > 255:
            raise CustomError(status_code=422, message="eventLocation must be less than 255 characters")
        return v

    @field_validator("latitude")
    @classmethod
    def validate_latitude(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < -90 or v > 90):
            raise CustomError(status_code=422, message="latitude must be between -90 and 90")
        return v

    @field_validator("longitude")
    @classmethod
    def validate_longitude(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < -180 or v > 180):
            raise CustomError(status_code=422, message="longitude must be between -180 and 180")
        return v

    class Config:
        orm_mode = True


class ArrangementCreateResponse(BaseModel):
    id: int
    projectId: int
    eventStartsOn:  Optional[datetime] = None
    eventEndsOn:  Optional[datetime] = None
    eventLocation: Optional[str] = None
    latitude: Optional[int] = None
    longitude: Optional[int] = None
    publishedOn:  Optional[datetime] = None
    expiredOn: Optional[datetime] = None
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    class Config:
        orm_mode = True
        extra = "ignore"

class ArrangementGetResponse(ArrangementCreateResponse):
    pass