from fastapi import APIRouter,Depends
from typing import List,Any
from sqlmodel import Session
from .event_services import  get_all_events,get_one_event
from app.model import Event
from app.database import  get_db
router=APIRouter(
    prefix="/api/v1/event",
    tags=["Events"]
)

@router.get("",response_model=list[Event])
def read_all_events(session:Session=Depends(get_db)):
    return get_all_events(session) # return json

@router.get("/{id}",response_model=Event)
def read_one(id:str,session:Session=Depends(get_db)):
    return get_one_event(int(id),session)