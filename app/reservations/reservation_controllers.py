from fastapi import APIRouter,Depends, HTTPException, Request
from sqlmodel import Session

from app.database import get_db
from app.model import Order
from app.reservations.reservation_interface import Reservation
from app.reservations.reservation_services import create_reservation

router=APIRouter(
    prefix="/api/v1/reservation"
)

@router.post("",response_model=object)
async def post_reservation(reservation:Reservation,session:Session= Depends(get_db)):
    print("=========hitting the controller==============")
    return  await create_reservation(reservation,session)

@router.post("/payments/callback")
async def orange_callback(request: Request, session: Session = Depends(get_db)):
    raw = await request.body()
    # 1. verify the signature using the headers described in Orange's "Callbacks" chapter
    # 2. parse the payload, find the order by reference ("order-<id>") or qrId
    # 3. idempotently set status PAID / FAILED (callbacks can be retried)
    # 4. generate the tickets if PAID
    return {"received": True}   # reply 2xx quickly, or Orange will retry


@router.get("/orders/{order_id}/status")
def order_status(order_id: int, session: Session = Depends(get_db)):
    order = session.get(Order, order_id)
    if not order:
        raise HTTPException(404)
    return {"status": order.status}