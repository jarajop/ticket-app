"""
QR payload signing for Dopamine event tickets.

The QR code is a *self-contained signed payload*: it embeds the ticket's
identifying data plus an HMAC-SHA256 signature computed with a secret key
(QRCODE_SECRET) that only the organizer holds. A door-scanning app (or a
simple offline script) can recompute the signature from the scanned data
and compare it to the embedded one -- if they match, the ticket is
authentic and untampered, with no network/database call required.

Trade-off to be aware of: because validation is fully offline, this alone
cannot prevent the *same* QR code from being scanned twice (replay /
"photo of someone else's ticket"). If you want to block re-entry with a
duplicate ticket, the scanning app should also mark `numero` as "used" in
a shared database (online check) the first time it's scanned. The
signature protects against forgery; a "used" flag (if you add one)
protects against replay.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import io
from dataclasses import dataclass

import qrcode


SEPARATOR = "|"


def _signature(payload: str, secret: str) -> str:
    """HMAC-SHA256 over the payload, truncated to 32 hex chars (128 bits).

    128 bits of HMAC output is already computationally infeasible to forge
    (this is not a length you'd ever brute force); truncating just keeps
    the QR code visually simpler/denser-free, which makes it scan more
    reliably on a phone camera at small print sizes.
    """
    digest = hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256)
    return digest.hexdigest()[:32]


def build_qr_payload(numero: int, nom: str, prenom: str, secret: str) -> str:
    """Build the signed string that gets encoded into the QR code."""
    payload = SEPARATOR.join([str(numero), nom.strip().upper(), prenom.strip().upper()])
    sig = _signature(payload, secret)
    return f"{payload}{SEPARATOR}{sig}"


@dataclass
class TicketVerification:
    valid: bool
    numero: int | None = None
    nom: str | None = None
    prenom: str | None = None
    reason: str | None = None


def verify_qr_payload(qr_data: str, secret: str) -> TicketVerification:
    """Re-derive the signature from a scanned QR string and check it.

    Use this in the door-scanning app / verification endpoint.
    """
    parts = qr_data.split(SEPARATOR)
    if len(parts) != 4:
        return TicketVerification(valid=False, reason="malformed_payload")

    numero_str, nom, prenom, given_sig = parts
    payload = SEPARATOR.join([numero_str, nom, prenom])
    expected_sig = _signature(payload, secret)

    # constant-time comparison to avoid timing side-channels
    if not hmac.compare_digest(expected_sig, given_sig):
        return TicketVerification(valid=False, reason="bad_signature")

    if not numero_str.isdigit():
        return TicketVerification(valid=False, reason="bad_numero")

    return TicketVerification(valid=True, numero=int(numero_str), nom=nom, prenom=prenom)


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
