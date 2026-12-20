from fastapi import APIRouter,Depends, HTTPException, Request
from sqlmodel import Session

from app.database import get_db
from app.model import Reservation
from app.reservations.reservation_interface import ReservationDto
from app.reservations.reservation_services import create_reservation

router=APIRouter(
    prefix="/api/v1/reservation"
)

@router.post("",response_model=object)
async def post_reservation(reservationdto:ReservationDto,session:Session= Depends(get_db)):
    print("=========hitting the controller==============")
    return  await create_reservation(reservationdto,session)



@router.get("/{reservation_id}/status")
def reservation_status(reservation_id:str, session: Session = Depends(get_db)):
    print("======================here th reservation id===================")
    print(reservation_id)
    reservation = session.get(Reservation, reservation_id)
    if not reservation:
        raise HTTPException(404)
    return {"status": reservation.status}