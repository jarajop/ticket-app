import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from .database import Base

class Client(Base):
    __tablename__ = "clients"

    id = Column(String, primary_key=True, index=True)
    prenom = Column(String, nullable=False)
    nom = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    phone = Column(String, unique=True, index=True)  
    tickets_bought_count = Column(Integer, default=0) 

    # Relationships
    orders = relationship("Order", back_populates="client")
    tickets = relationship("Ticket", back_populates="client")


class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True, index=True)
    client_id = Column(String, ForeignKey("clients.id"), index=True) # Fixed ForeignKey syntax
    ticket_count = Column(Integer, nullable=False)
    status = Column(String, default="Pending")
    details = Column(JSONB)                                         # Fixed JSONB naming
    detail_response_order = Column(JSONB)                           # Fixed == and snake_case

    # Relationships
    client = relationship("Client", back_populates="orders")
    tickets = relationship("Ticket", back_populates="order")


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(String, primary_key=True, index=True)
    client_id = Column(String, ForeignKey("clients.id"), index=True) # Fixed ForeignKey syntax
    order_id = Column(String, ForeignKey("orders.id"), index=True)   # Fixed ForeignKey syntax
    amount = Column(Integer, nullable=False,default=2000)
    ticket_rank=Column(Integer,index=True)
    created_at = Column(DateTime, default=datetime.date.today)
    sent_at = Column(DateTime, nullable=True)
    used_at = Column(DateTime, nullable=True)                          
    # Relationships
    client = relationship("Client", back_populates="tickets")
    order = relationship("Order", back_populates="tickets")