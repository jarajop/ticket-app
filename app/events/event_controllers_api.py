from fastapi import APIRouter,Depends
from typing import List,Any
from app.database import engine,get_db
from sqlmodel import Session
from app.events.event_interface import EventRead
from app.events.event_services import  get_all_events,get_one_event
from app.model import Event
from app.database import  get_db
router=APIRouter(
    prefix="/api/v1/event",
    tags=["Events"]
)

@router.get("",response_model=list[Event])
def read_all_events(session:Session=Depends(get_db)):
    return get_all_events(session) # return json

@router.get("/{id}",response_model=EventRead)
def read_one(id:str,session:Session=Depends(get_db)):
    return get_one_event(id,session)


if __name__=="__main__":
    session = Session(engine)
    event=read_one("4fef6012-6d6b-4074-93db-d2484b9d2ea1",session)
    print(event.categories)                    # list of CategorieReservation
    print([c.label for c in event.categories])