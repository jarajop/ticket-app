
import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from app.database import Base

import uuid


class Event(Base):
    __tablename__ = "events"
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    name =Column(String,nullable=False)
    owner_name= Column(String, nullable=False)
    owner_email= Column(String, nullable=False)
    owner_tel= Column(String, nullable=False)
    img_prinicipal_url=Column(String,nullable=True)
    event_cat=Column(String,nullable=False,default="default")
    created_at = Column(DateTime, default=datetime.datetime.now)
    start_date=Column(DateTime,nullable=False)
    end_date=Column(DateTime,nullable=False)

    #relationship
    orders= relationship("Order",back_populates="event")
    tickets= relationship("Ticket",back_populates="event")