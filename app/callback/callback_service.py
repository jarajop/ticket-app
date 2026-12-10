
from fastapi import HTTPException
import hmac, hashlib, time

from sqlmodel import Session

from app.callback.callback_interface import TransactionCallBack, TransactionStatusEnum
from app.model import Reservation
from app.reservations.reservation_interface import ReservationStatus

SECRET="secret_key"

def verify(raw: bytes, ts: str, sig: str):
    if abs(time.time() - int(ts)) > 300:
        raise HTTPException(status_code=401,detail= "expired")
    expected = hmac.new(SECRET.encode(), f"{ts}.".encode() + raw, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, sig):   # constant-time
        raise HTTPException(status_code=401,detail= "bad signature")

def update_reservation(transactionCallBack:TransactionCallBack,session:Session):
    reservation=session.get(Reservation,transactionCallBack.reference)
    if reservation==None:
        raise HTTPException(status_code=404,detail=f"no reservation with id {transactionCallBack.reference} was found")
    reservation.status=transactionCallBack.status #to change
    session.add(reservation)
    session.commit()
    session.refresh(reservation)
    return reservation



def handle_ticket_generation(reservation:Reservation):
    if reservation.status==ReservationStatus.PENDING:
            raise HTTPException(status_code=404,detail=f"the reservation number {reservation.id} is still pending  no ticket available yet, if your money were taken contact us")
    if reservation.status!=ReservationStatus.CANCELLED:
        raise HTTPException(status_code=404,detail=f"the reservation number {reservation.id} failed no ticket available, if your money were taken contact us")
    
    if reservation.status!=ReservationStatus.EXPIRED:
            raise HTTPException(status_code=404,detail=f"the reservation number {reservation.id} expired no ticket available, if your money were taken contact us")

    