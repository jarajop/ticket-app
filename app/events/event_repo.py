
from sqlalchemy.orm import Session
from sqlalchemy import select 
from app.events.event_interface import EventInterface
from app.database import get_db , engine
from app.model  import Event
from sqlalchemy.orm import Session

class EventRepo:

    def __init__(self,session:Session):
        self.session=session

    def getAll(self):
        smt=select(Event)
        return self.session.scalars(smt).all()

    def createOne(self,event:EventInterface):
        event_one=Event(
            name=event.name,
            owner_name= event.owner_name,
            owner_email=event.owner_email,
            owner_tel= event.owner_tel,
            event_cat=event.event_cat,
            start_date=event.start_date,
            end_date=event.end_date
            )
        
        self.session.add(event_one)
        self.session.commit()
        
        return event_one


session=Session(engine)
eventRepo=EventRepo(session)
events=eventRepo.getAll()

one_event = EventInterface(
    name="brunch1",
    owner_name="cheikh",
    owner_email="cheikh@gmail.com",
    owner_tel="776629721",
    event_cat="default",
    start_date="2024-09-12",
    end_date="2024-12-23"

)

event=eventRepo.createOne(one_event)
print(event)
session.close