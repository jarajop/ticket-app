from sqlmodel import SQLModel


class TicketPaper(SQLModel):
    id: str
    qr_code: str

    first_name: str
    last_name: str

    category_label: str
    price: int

    event_name: str
    event_category: str
    event_description: str
    event_location: str

    start_date: str
    end_date: str

    ticket_rank: int