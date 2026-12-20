from sqlmodel import Sequence, select
from app.database import engine,get_db
from sqlmodel import Session
from app.events import event_repo
from sqlmodel import select, func
from fastapi import Depends, HTTPException
from app.events.event_interface import CreateEvent  
from app.model import Event
from datetime import datetime
from typing import List
import uuid

def get_all_events(session:Session)->list[Event]:
    events=session.exec(select(Event)).all()
    return events

def create_event(payload:CreateEvent,session:Session)->Event:
    #check if the event is in a good form
    event= Event.model_validate(payload)
    session.add(event)
    session.commit()
    session.refresh(event)
    return event


def get_one_event(id:str,session:Session)->Event:
    event=event_repo.get_by_id(id,session)
    if not event:
        raise HTTPException(status_code=404,detail=f"Event with id {id} do not exist ")
    return event


if __name__=='__main__':
    session = Session(engine)
