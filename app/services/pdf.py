"""
Renders the ticket Jinja2 template to a PDF (bytes) using WeasyPrint.
"""
from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

from fastapi.templating import Jinja2Templates


from jinja2 import Environment, FileSystemLoader, select_autoescape
from weasyprint import HTML

#from app.db.store import Ticket
from .qr import build_qr_payload, generate_qr_data_uri



TEMPLATES_DIR = Path(__file__).resolve().parent.parent.parent / "templates"
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

BASE_DIR=Path(__file__).resolve().parent.parent.parent

print(BASE_DIR)
templates=Jinja2Templates(directory=BASE_DIR/"templates")

_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(["html"]),
)


@lru_cache(maxsize=1)
def _logo_data_uri() -> str:
    """Read the logo once and cache it as a base64 data URI -- avoids
    WeasyPrint needing filesystem/base_url access for every render."""
    logo_path = BASE_DIR/"templates/static/logo.png" 
    data = logo_path.read_bytes()
    b64 = base64.b64encode(data).decode("ascii")
    return f"data:image/png;base64,{b64}"


def render_ticket_pdf(ticket, code_ticket:str, ticket_rank:str, qrcode_secret: str) -> bytes:
    """Render a single ticket (Ticket row -> PDF bytes)."""
    qr_payload = build_qr_payload(
        numero=ticket.id, nom=ticket.client.prenom, prenom=ticket.client.nom, secret=qrcode_secret
    )
    qr_src = generate_qr_data_uri(qr_payload)

    template = _env.get_template("ticket.html")

    html_content = template.render(
        prenom=ticket.client.prenom,
        nom= ticket.client.nom,
        code_ticket=code_ticket,
        ticket_rank=ticket_rank,
        logo_src=_logo_data_uri(),
        qr_src=qr_src,
    )

    pdf_bytes = HTML(string=html_content).write_pdf()
    return pdf_bytes
