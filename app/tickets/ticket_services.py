import base64
import io

import qrcode
from sqlmodel import Session
from dotenv import load_dotenv
from app.model import Reservation, Ticket
from app.services.pdf import render_ticket_pdf
from app.tickets.ticket_interface import TicketPaper
import os

load_dotenv()

QRCODE_SECRET=os.getenv("QRCODE_SECRET","cheikh")

def ticket_generation(
    reservation: Reservation,
    session: Session
) -> tuple[list[TicketPaper], list[bytes]]:

    tickets = save_ticket(reservation, session)

    ticket_papers = []
    pdf_files = []

    for ticket in tickets:

        paper = build_ticket_context(ticket)

        pdf_bytes = render_ticket_pdf(paper)

        ticket_papers.append(paper)
        pdf_files.append(pdf_bytes)

    return ticket_papers, pdf_files


def save_ticket(reservation: Reservation,session: Session) -> list[Ticket]:
    tickets = []

    try:
        for rank in range(1, reservation.number_of_tickets + 1):

            ticket = Ticket(
                client_id=reservation.client_id,
                reservation_id=reservation.id,
                event_id=reservation.event_id,
                categorie_id=reservation.categorie_id,
                price=reservation.unit_price,
                ticket_rank=rank
            )

            session.add(ticket)
            tickets.append(ticket)

        session.commit()

        for ticket in tickets:
            session.refresh(ticket)

        return tickets

    except Exception:
        session.rollback()
        raise


def generate_qr_data_uri(data: str) -> str:
    """Render the QR code as a PNG and return it as a base64 data: URI,
    ready to drop straight into an <img src="..."> in the Jinja2 template.
    Embedding as a data URI (instead of a temp file) keeps PDF generation
    self-contained -- no filesystem cleanup, works fine in serverless too.
    """
    qr = qrcode.QRCode(
        version=None,  # auto-size to fit the data
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=2,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#181818", back_color="white")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"    


def build_ticket_context(ticket: Ticket) -> TicketPaper:

    client = ticket.client
    event = ticket.event
    category = ticket.categorie_reservation

    return TicketPaper(
        id=str(ticket.id),

        first_name=client.first_name,
        last_name=client.last_name,

        category_label=category.label,
        price=ticket.price,

        event_name=event.name,
        event_category=event.event_cat,
        event_description=event.description,
        event_location=(
            "Online" if event.is_online else event.lieux
        ),

        start_date=event.start_date.strftime("%d/%m/%Y %H:%M"),
        end_date=event.end_date.strftime("%d/%m/%Y %H:%M"),

        ticket_rank=ticket.ticket_rank  or 0,

        qr_code=generate_qr_data_uri(str(ticket.id))
    )