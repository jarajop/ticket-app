import uuid
from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import  CheckConstraint, Field, SQLModel, Relationship

from app.callback.callback_interface import TransactionStatusEnum
from app.reservations.reservation_interface import ReservationStatus


class Event(SQLModel, table=True):
    __tablename__ = "events"

    id: str = Field(
        primary_key=True,
        index=True,
        default_factory=lambda: str(uuid.uuid4())
    )

    name: str = Field(nullable=False)
    owner_name: str = Field(nullable=False)
    owner_email: str = Field(nullable=False)
    owner_tel: str = Field(nullable=False)

    main_image_url: Optional[str] = None
    description: str = Field(nullable=False)
    lieux: str = Field(nullable=False)

    is_online: bool = Field(default=False, nullable=False)
    is_free: bool = Field(default=False, nullable=False)

    min_price: int = Field(default=0, nullable=False)
    event_cat: str = Field(default="default", nullable=False)
    created_at: datetime = Field(
    default_factory=lambda: datetime.now(timezone.utc),
    )
    start_date: datetime = Field(nullable=False)
    end_date: datetime = Field(nullable=False)

    reservations: List["Reservation"] = Relationship(
        back_populates="event"
    )
    tickets: List["Ticket"] = Relationship(
        back_populates="event"
    )
    categories: List["CategorieReservation"] = Relationship(
        back_populates="event"
    )

class CategorieReservation(SQLModel, table=True):
    __tablename__ = "categorie_reservations"

    __table_args__ = (
        CheckConstraint("price >= 0", name="ck_category_price"),

        CheckConstraint(
            "max_to_buy IS NULL OR max_to_buy > 0",
            name="ck_category_max_to_buy"
        ),

        CheckConstraint(
            "number_ticket_available IS NULL OR number_ticket_available >= 0",
            name="ck_category_available"
        ),
    )

    id: str = Field(
        primary_key=True,
        index=True,
        default_factory=lambda: str(uuid.uuid4())
    )

    event_id: str = Field(foreign_key="events.id", index=True)

    price: int = Field(nullable=False)

    label: str = Field(nullable=False)

    max_to_buy: Optional[int] = Field(default=None)
    number_ticket_available: Optional[int] = Field(default=None)
    

    event: Event = Relationship(back_populates="categories")

    tickets: List["Ticket"] = Relationship(
        back_populates="categorie_reservation"
    )
    reservations: List["Reservation"] = Relationship(back_populates="categorie")
    

class Client(SQLModel, table=True):
    __tablename__ = "clients"

    id: str = Field(primary_key=True, index=True, default_factory=lambda: str(uuid.uuid4())
)
    #id: int | None = Field(primary_key=True, index=True, default=None)

    first_name: str = Field(nullable=False)
    last_name: str = Field(nullable=False)
    email: Optional[str] = Field(default=None, unique=True, index=True)
    phone: Optional[str] = Field(default=None, unique=True, index=True)
    tickets_bought_count: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.now)

    # Relationships
    reservations: List["Reservation"] = Relationship(back_populates="client")
    tickets: List["Ticket"] = Relationship(back_populates="client")


class Reservation(SQLModel, table=True):
    __tablename__ = "reservations"

    __table_args__ = (
        CheckConstraint(
            "number_of_tickets > 0",
            name="ck_reservation_quantity"
        ),
        CheckConstraint(
            "unit_price >= 0",
            name="ck_reservation_unit_price"
        ),
        CheckConstraint(
            "total_amount >= 0",
            name="ck_reservation_total"
        ),
    )

    id: str = Field(primary_key=True,index=True,default_factory=lambda: str(uuid.uuid4()))
    client_id: str = Field(foreign_key="clients.id", index=True)
    event_id: str = Field(foreign_key="events.id", index=True)
    categorie_id: str = Field(foreign_key="categorie_reservations.id",index=True)
    number_of_tickets: int = Field(nullable=False, gt=0)
    unit_price: int = Field(nullable=False)
    total_amount: int = Field(nullable=False)
    status: ReservationStatus = Field(default=ReservationStatus.PENDING)
    details: Optional[dict] = Field(default=None,sa_column=Column(JSONB))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    #Relationships
    client: Client = Relationship(back_populates="reservations")
    event: Event = Relationship(back_populates="reservations")
    categorie: CategorieReservation = Relationship(back_populates="reservations")
    tickets: List["Ticket"] = Relationship(back_populates="reservation")


class Ticket(SQLModel, table=True):
    __tablename__ = "tickets"

    __table_args__ = (
        CheckConstraint(
            "price >= 0",
            name="ck_ticket_price"
        ),
    )
    id: str = Field(primary_key=True, index=True,default_factory=lambda: str(uuid.uuid4())
)

    client_id: str = Field(foreign_key="clients.id", index=True, nullable=False)
    reservation_id: str = Field(foreign_key="reservations.id", index=True, nullable=False)
    event_id: str = Field(foreign_key="events.id", index=True, nullable=False)
    categorie_id:str= Field(foreign_key="categorie_reservations.id", index=True, nullable=False)

    price: int = Field(default=200, nullable=False)
    ticket_rank: Optional[int] = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=datetime.now)
    sent_at: Optional[datetime] = None
    used_at: Optional[datetime] = None

    # Relationships
    client: Client = Relationship(back_populates="tickets")
    reservation: Reservation = Relationship(back_populates="tickets")
    event: Event = Relationship(back_populates="tickets")
    categorie_reservation: CategorieReservation = Relationship(back_populates="tickets")
