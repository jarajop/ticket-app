from sqlalchemy import select
from app.database import Base, engine
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from fastapi import Query
from events.event_interface inmport EventInterface
session = Session(engine)


def get_all_events():
    events=select(Event)
    print(Event)

def create_event(event:EventInterface):
    with 

    