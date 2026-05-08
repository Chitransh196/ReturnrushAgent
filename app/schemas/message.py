from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class MessageOut(BaseModel):
    id: int
    customer_id: int
    message_text: str
    stage: int
    status: str
    sent_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


class DashboardRow(BaseModel):
    message_id: int
    customer_phone: str
    last_visit: datetime
    message_text: str
    stage: int
    status: str
