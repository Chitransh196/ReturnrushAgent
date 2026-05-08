from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CaptureRequest(BaseModel):
    phone: str
    token: str


class CustomerOut(BaseModel):
    id: int
    phone: str
    cafe_id: int
    first_visit: datetime
    last_visit: datetime

    model_config = {"from_attributes": True}
