from datetime import datetime
from sqlmodel import SQLModel

class CreateEvent(SQLModel):
    name: str
    owner_name: str
    img_prinicipal_url:str | None=None
    owner_email: str
    owner_tel: str
    event_cat: str
    start_date: datetime   
    end_date: datetime
    min_price:float
    is_free:bool
    is_online:bool
    description:str
    lieux:str
    maxToBuy:int | None=None
    maxTicketAvailable:int | None=None

    



