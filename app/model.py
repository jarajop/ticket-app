import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from .database import Base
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


class Client(Base):
    __tablename__ = "clients"

    id = Column(String, primary_key=True, index=True,default=lambda: str(uuid.uuid4()))
    prenom = Column(String, nullable=False)
    nom = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    phone = Column(String, unique=True, index=True)  
    tickets_bought_count = Column(Integer, default=0) 
    created_at = Column(DateTime, default=datetime.datetime.now)

    # Relationships
    orders = relationship("Order", back_populates="client")
    tickets = relationship("Ticket", back_populates="client")


class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True, index=True,default=lambda: str(uuid.uuid4()))
    client_id = Column(String, ForeignKey("clients.id"), index=True) # Fixed ForeignKey syntax
    event_id = Column(String, ForeignKey("events.id"), index=True)
    ticket_count = Column(Integer, nullable=False)
    status = Column(String, default="Pending") #ici je dois faire un enum
    details = Column(JSONB)                                         # Fixed JSONB naming
    detail_response_order = Column(JSONB)                           # Fixed == and snake_case
    created_at = Column(DateTime, default=datetime.datetime.now)

    # Relationships
    client = relationship("Client", back_populates="orders")
    tickets = relationship("Ticket", back_populates="order")
    event= relationship("Event",back_populates="orders")


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(String, primary_key=True, index=True,default=lambda: str(uuid.uuid4()))
    client_id = Column(String, ForeignKey("clients.id"), index=True,nullable=False) # Fixed ForeignKey syntax
    order_id = Column(String, ForeignKey("orders.id"), index=True,nullable=False)   # Fixed ForeignKey syntax
    event_id=Column(String,ForeignKey("events.id"),index=True,nullable=False)
    amount = Column(Integer, nullable=False,default=200)
    ticket_rank=Column(Integer,index=True)
    created_at = Column(DateTime, default=datetime.datetime.now)
    sent_at = Column(DateTime, nullable=True)
    used_at = Column(DateTime, nullable=True)  

    # Relationships
    client = relationship("Client", back_populates="tickets")
    order = relationship("Order", back_populates="tickets")
    event = relationship("Event",back_populates="tickets")