from sqlmodel import Session

from app.model import Reservation, Ticket

def save_ticket():
    pass
def ticket_generation(reservation:Reservation,session:Session):
    ticket= Ticket()