"""
Async email sending with a PDF attachment, via aiosmtplib (no heavyweight
framework dependency, plays nicely with FastAPI's async def routes).
"""
from __future__ import annotations
from dotenv import load_dotenv
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

from app.tickets.ticket_interface import TicketPaper


load_dotenv()
APP_PASSWORD=os.getenv("APP_PASSWORD")
assert  APP_PASSWORD!=None


async def send_pdf_email(to_email: str, subject: str, html_body: str, tickets:list[TicketPaper], pdf_files: list):
    sender_email = "cenn926@gmail.com"
    # CRITICAL: Use an environment variable for this in production!

    msg = MIMEMultipart("mixed")
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = to_email

    # Create a sub-container for the HTML body text
    msg_body = MIMEMultipart("alternative")
    msg_body.attach(MIMEText(html_body, "html"))
    msg.attach(msg_body)
    # Attach the HTML payload
    for pdf_bytes,ticket in zip(pdf_files, tickets):
        filename = f"billet_{ticket.event_name}.pdf"
        # MIMEApplication safely packages the raw bytes natively
        part = MIMEApplication(pdf_bytes, _subtype="pdf")
        part.add_header("Content-Disposition", "attachment", filename=filename)
        # Bind it to the root email object
        msg.attach(part)

    try:
        # Connect to Gmail's secure SSL SMTP server
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, APP_PASSWORD)
            server.sendmail(sender_email, to_email, msg.as_string())
        print(f"Successfully sent email to {to_email}!")
    except Exception as e:
        print(f"Failed to send email: {e}")

