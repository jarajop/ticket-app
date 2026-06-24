"""
Main ticket workflow: create a ticket row (assigns numero), render its PDF,
email it to the buyer.
"""
from __future__ import annotations
import datetime
import os
#from app.db.store import Ticket, create_ticket, mark_sent
from .mailer import send_pdf_email
from .pdf import render_ticket_pdf
from ..interfaces.interface import TicketInterface
from ..database import Base, engine
from sqlalchemy.orm import Session
from dotenv import load_dotenv

load_dotenv()

EMAIL_SUBJECT = "Votre billet \u2013 Remise de parch\u00e9mins DOPAMINE (19 juillet)"

EMAIL_HTML_TEMPLATE = """\
<div style="font-family: Arial, sans-serif; color:#181818; max-width:480px;">
  <h2 style="color:#14759D;">Bonjour {prenom},</h2>
  <p>Votre billet pour la c\u00e9r\u00e9monie de <strong>remise de parch\u00e9mins</strong>
     de la 11\u00e8me promotion sortante de M\u00e9decine IPFORMED est joint
     \u00e0 cet e-mail au format PDF.</p>
  <p>
    <strong>Date&nbsp;:</strong> Dimanche 19 juillet \u00e0 13h00<br>
    <strong>Lieu&nbsp;:</strong> Th\u00e9\u00e2tre National Daniel Sorano<br>
    <strong>Parrain :</strong> Pr. Elhadji Amadou Lamine Bathily
    <strong>Num\u00e9ro de billet&nbsp;:</strong> {numero_format}
  </p>
  <p>Pr\u00e9sentez le QR code de ce billet (\u00e0 l'\u00e9cran ou imprim\u00e9) \u00e0 l'entr\u00e9e.</p>
  <p style="color:#6b7b80; font-size:13px;">DOPAMINE</p>
</div>
"""

session = Session(engine)
MAX_TICKET=os.getenv("MAX_TICKET",250)


async def process_ticket_delivery(client: Client, tickets: list, qrcode_secret: str):
    """Handles PDF compilations and pushes delivery payloads to Resend."""
    pdf_bytes_list = []
    
    # Render each individual unique database ticket
    for ticket in tickets:
        code_ticket = f"N°{ticket.id}" 
        ticket_rank=f"N°{ticket.ticket_rank:04d}" 
        pdf_bytes = render_ticket_pdf(ticket=ticket, code_ticket=code_ticket,ticket_rank=ticket_rank, qrcode_secret=qrcode_secret)
        pdf_bytes_list.append(pdf_bytes)

    # Contextually populate variables into the template dynamically
    html_body = EMAIL_HTML_TEMPLATE.format(
        prenom=client.prenom, 
        #count=len(tickets),
        numero_format=f"CMD-{datetime.date.today().year}-{client.id[:6].upper()}"
    )

    await send_pdf_email(
        to_email=client.email,
        subject=EMAIL_SUBJECT,
        html_body=html_body,
        tickets=tickets,
        pdf_files=pdf_bytes_list
    )

async def send_ticket_to_mail(ticket, QRCODE_SECRET: str) -> bytes:
    """
    Renders `context`'s ticket as a PDF (with a signed, name-bound QR code)
    and emails it as an attachment.

    `context` is expected to expose `.email`, `.prenom`, `.nom`, `.numero`
    and `.numero_format` -- i.e. a `Ticket` row, normally obtained from
    `create_ticket(...)` right before calling this function.

    Returns the PDF bytes too (handy for tests, or for also offering a
    "download your ticket" link on a confirmation page).
    """
    email = tickets[0].email

    numero_format = f"N°{ticket.numero:04d}"
    pdf_bytes_list=[]
    for ticket in tickets:
        pdf_bytes = render_ticket_pdf(ticket,numero_format, QRCODE_SECRET)
        pdf_bytes_list.appendd(pdf_bytes)

    html_body = EMAIL_HTML_TEMPLATE.format(
        prenom=prenom, numero_format=numero_format
    )

    await send_pdf_email(
        to_email=email,
        subject=EMAIL_SUBJECT,
        html_body=html_body,
        pdf_bytes=pdf_bytes_list,
        pdf_filename=f"billet_dopamine.pdf",
    )

    #mark_sent(context.numero)
    return pdf_bytes


async def create_and_send_ticket(ticket_payload:TicketInterface,number_ticket_bought:int, QRCODE_SECRET:str) -> Ticket:
    
    #verifier of the last ticket
    #verifier si ticket ne depasse pas 250
    total_rows = session.scalar(select(func.count(Ticket.id)))
    if(total_rows + number_ticket_bought>250):
        print(" le nombre de tickets restant disponible est trop petit veillez diminuer votre commande")
        return 
    #enregistrer toute les tickets
    tickets=[]
    for i in range(1,number_ticket+1):
        ticket_number=total_rows+i
        ticket= TicketInterface(prenom=prenom,nom=nom,email=email,number=ticket_number)
        with Session(engine) as session:
            session.add(ticket)
            session.commit()
        tickets.append(ticket)

    print(tickets)
    await send_ticket_to_mail(tickets, QRCODE_SECRET)
    return ticket
