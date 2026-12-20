from datetime import datetime
from typing import List, Optional

from pydantic import model_validator
from sqlmodel import SQLModel, Field


class CategoryCreateInEvent(SQLModel):
    """Category sent nested inside CreateEvent (event_id is not known yet)."""
    label: str = Field(min_length=1)
    price: int = Field(ge=0)
    max_to_buy: Optional[int] = Field(default=None, gt=0)
    number_ticket_available: Optional[int] = Field(default=None, ge=0)


class CreateCategoriesReservation(CategoryCreateInEvent):
    """Standalone creation (add a category to an existing event)."""
    event_id: str


class CreateEvent(SQLModel):
    name: str
    owner_name: str
    owner_email: str
    owner_tel: str

    main_image_url: Optional[str] = None
    description: str
    lieux: str

    event_cat: str = "default"
    is_online: bool = False
    is_free: bool = False

    start_date: datetime
    end_date: datetime

    categories: List[CategoryCreateInEvent] = Field(min_length=1)

    @model_validator(mode="after")
    def check_event(self):
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")

        prices = [c.price for c in self.categories]
        if self.is_free and any(p > 0 for p in prices):
            raise ValueError("A free event cannot have paid categories")

        labels = [c.label.strip().lower() for c in self.categories]
        if len(labels) != len(set(labels)):
            raise ValueError("Category labels must be unique")
        return self

    @property
    def computed_min_price(self) -> int:
        return min(c.price for c in self.categories)

class CategoryRead(SQLModel):
    id: str
    label: str
    price: int
    max_to_buy: Optional[int] = None
    number_ticket_available: Optional[int] = None


class EventRead(SQLModel):
    id: str
    name: str
    owner_name: str
    owner_email: str
    owner_tel: str
    main_image_url: Optional[str] = None
    description: str
    lieux: str
    is_online: bool
    is_free: bool
    min_price: int
    event_cat: str
    created_at: datetime
    start_date: datetime
    end_date: datetime
    categories: List[CategoryRead] = []