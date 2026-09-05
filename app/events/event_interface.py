
from pydantic import BaseModel,EmailStr
from datetime import datetime


class EventInterface(BaseModel):
    name: str
    owner_name: str
    owner_email: EmailStr
    owner_tel: str
    event_cat: str
    start_date: datetime
    end_date: datetime


