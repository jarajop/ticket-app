import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, SQLModel, Relationship


class Event(SQLModel, table=True):
    __tablename__ = "events"

    id: uuid.UUID = Field(primary_key=True, index=True, default_factory=uuid.uuid4)
    #id: int | None = Field(primary_key=True, index=True, default=None)

    name: str = Field(nullable=False)
    owner_name: str = Field(nullable=False)
    owner_email: str = Field(nullable=False)    
    owner_tel: str = Field(nullable=False)
    img_prinicipal_url: Optional[str] = None
    description:str=Field(nullable=False)
    lieux:str=Field(nullable=False)
    is_online:bool | None= Field(nullable=False,default=False)
    min_price:float=Field(nullable=False)
    is_free:bool|None =Field(default=False)
    event_cat: str = Field(default="default", nullable=False)
    created_at: datetime = Field(default_factory=datetime.now)
    start_date: datetime = Field(nullable=False)
    end_date: datetime = Field(nullable=False)
    maxToBuy:int | None =Field(nullable=True,default=None) #by client
    maxTicketAvailable: int |None =Field(nullable=True,default=None)

    # Relations
    orders: List["Order"] = Relationship(back_populates="event")
    tickets: List["Ticket"] = Relationship(back_populates="event")


class Client(SQLModel, table=True):
    __tablename__ = "clients"

    id: uuid.UUID = Field(primary_key=True, index=True, default_factory=uuid.uuid4)
    #id: int | None = Field(primary_key=True, index=True, default=None)

    prenom: str = Field(nullable=False)
    nom: str = Field(nullable=False)
    email: Optional[str] = Field(default=None, unique=True, index=True)
    phone: Optional[str] = Field(default=None, unique=True, index=True)
    ticketsBoughtCount: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.now)

    # Relationships
    orders: List["Order"] = Relationship(back_populates="client")
    tickets: List["Ticket"] = Relationship(back_populates="client")


class Order(SQLModel, table=True):
    __tablename__ = "orders"

    id: uuid.UUID = Field(primary_key=True, index=True, default_factory=uuid.uuid4)
    #id: int | None = Field(primary_key=True, index=True, default=None)

    clientId: int = Field(foreign_key="clients.id", index=True)
    eventId: int = Field(foreign_key="events.id", index=True)
    numberOfTicket: int = Field(nullable=False)
    status: str = Field(default="PENDING")  # ici je dois faire un enum
    details: Optional[dict] = Field(default=None, sa_column=Column(JSONB))
    detailResponseOrder: Optional[dict] = Field(default=None, sa_column=Column(JSONB))
    createdAt: datetime = Field(default_factory=datetime.now)

    # Relationships
    client: Client = Relationship(back_populates="orders")
    event: Event = Relationship(back_populates="orders")

    tickets: List["Ticket"] = Relationship(back_populates="order")


class Ticket(SQLModel, table=True):
    __tablename__ = "tickets"

    id: uuid.UUID = Field(primary_key=True, index=True, default_factory=uuid.uuid4)

    client_id: uuid.UUID = Field(foreign_key="clients.id", index=True, nullable=False)
    order_id: uuid.UUID = Field(foreign_key="orders.id", index=True, nullable=False)
    event_id: uuid.UUID = Field(foreign_key="events.id", index=True, nullable=False)


    amount: int = Field(default=200, nullable=False)
    ticket_rank: Optional[int] = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=datetime.now)
    sent_at: Optional[datetime] = None
    used_at: Optional[datetime] = None

    # Relationships
    client: Client = Relationship(back_populates="tickets")
    order: Order = Relationship(back_populates="tickets")
    event: Event = Relationship(back_populates="tickets")