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

import resend

load_dotenv()
API_KEY=os.getenv("RESEND_API_KEY")
APP_PASSWORD=os.getenv("APP_PASSWORD")

resend.api_key = API_KEY


async def send_pdf_email(to_email: str, subject: str, html_body: str, pdf_files: list):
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
    for index, pdf_bytes in enumerate(pdf_files, start=1):
        filename = f"billet_{index:04d}.pdf"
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


async def send_pdf_email_1(to_email: str, subject: str, html_body: str, pdf_files: list) -> None:
    """Transmits the compiled layout and multi-ticket attachments via Resend."""
    attachments = []
    
    # Correctly map each individual raw byte string to its own attachment
    for index, pdf_bytes in enumerate(pdf_files, start=1):
        attachments.append({
            "content": list(pdf_bytes),  # Converts raw bytes into an integer array for Resend
            "filename": f"billet_{index:02d}.pdf",
        })
    print(to_email)
    resend.Emails.send({
        "from": "onboarding@resend.dev", # Update to your domain in production
        "to": "sendev1499@gmail.com",
        "subject": subject,
        "html": html_body,
        "attachments": attachments
    })

