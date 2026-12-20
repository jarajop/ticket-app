
from fastapi import HTTPException
import hmac, hashlib, time

from sqlmodel import Session

from app.callback.callback_interface import TransactionCallBack, TransactionStatusEnum
from app.model import Reservation
from app.reservations.reservation_interface import ReservationStatus
from app.services.mailer import send_pdf_email
from app.tickets.ticket_services import ticket_generation

SECRET="secret_key"

def verify(raw: bytes, ts: str, sig: str):
    if abs(time.time() - int(ts)) > 300:
        raise HTTPException(status_code=401,detail= "expired")
    expected = hmac.new(SECRET.encode(), f"{ts}.".encode() + raw, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, sig):   # constant-time
        raise HTTPException(status_code=401,detail= "bad signature")

def update_reservation(transactionCallBack:TransactionCallBack,session:Session):
    print("===========HERE IN UPDATE RESERVATION====================")
    reservation=session.get(Reservation,transactionCallBack.reference)
    if reservation==None:
        raise HTTPException(status_code=404,detail=f"no reservation with id {transactionCallBack.reference} was found")
    if transactionCallBack.status == TransactionStatusEnum.SUCCESS:
        reservation.status = ReservationStatus.SUCCESS

    elif transactionCallBack.status == TransactionStatusEnum.FAILED:
        reservation.status = ReservationStatus.CANCELLED

    else:
        reservation.status = ReservationStatus.PENDING
    session.add(reservation)
    session.commit()
    session.refresh(reservation)
    print(reservation)
    return reservation


async def handle_ticket_generation(reservation:Reservation,session:Session):
    if reservation.status==ReservationStatus.PENDING:
            raise HTTPException(status_code=404,detail=f"the reservation number {reservation.id} is still pending  no ticket available yet, if your money were taken contact us")
    if reservation.status==ReservationStatus.CANCELLED:
        raise HTTPException(status_code=404,detail=f"the reservation number {reservation.id} failed no ticket available, if your money were taken contact us")
    
    if reservation.status==ReservationStatus.EXPIRED:
            raise HTTPException(status_code=404,detail=f"the reservation number {reservation.id} expired no ticket available, if your money were taken contact us")
    ticket_papers, pdf_files = ticket_generation(
    reservation,
    session
    )
    
    await  send_pdf_email(
        to_email=reservation.client.email,
        subject=f"Vos billets - {reservation.event.name}",
        html_body="<h2>Merci pour votre réservation !</h2><p>Vos billets sont en pièces jointes.</p>",
        tickets=ticket_papers,
        pdf_files=pdf_files
    )

    