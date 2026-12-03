from sqlmodel import select
from app.database import engine,get_db
from sqlmodel import Session
from sqlmodel import select, func
from fastapi import Depends, HTTPException
from .event_interface import CreateEvent  
from app.model import Event
from datetime import datetime
from typing import List
import uuid

def get_all_events(session:Session)->List[Event]:
    events=session.exec(select(Event)).all()
    return events

def create_event(payload:CreateEvent,session:Session)->Event:
    #check if the event is in a good form
    event= Event.model_validate(payload)
    session.add(event)
    session.commit()
    session.refresh(event)
    return event


def get_one_event(id:int,session:Session)->Event:
    event=session.get(Event,id)
    if not event:
        raise HTTPException(status_code=404,detail=f"Event with id {id} do not exist ")
    return event


if __name__=='__main__':
    session = Session(engine)


    events = [
        CreateEvent(
            name="Dakar Tech Conference",
            owner_name="Amadou Ndiaye",
            owner_email="amadou@example.com",
            owner_tel="771234567",
            event_cat="Technology",
            img_prinicipal_url="http://picsum.photos/200",
            start_date=datetime(2026, 10, 10, 9, 0),
            end_date=datetime(2026, 10, 10, 18, 0),
            min_price=5000,
            is_free=False,
            is_online=False,
            description="Une conférence dédiée aux nouvelles technologies et à l'innovation au Sénégal.",
            lieux="Dakar, Sénégal"
        ),

        CreateEvent(
            name="Workshop Python",
            owner_name="Fatou Diop",
            owner_email="fatou@example.com",
            img_prinicipal_url="http://picsum.photos/200",
            owner_tel="781234567",
            event_cat="Formation",
            start_date=datetime(2026, 10, 15, 10, 0),
            end_date=datetime(2026, 10, 15, 16, 0),
            min_price=10000,
            is_free=False,
            is_online=True,
            description="Formation pratique pour apprendre les bases de Python.",
            lieux="En ligne"
        ),

        CreateEvent(
            name="Concert Live Dakar",
            owner_name="Moussa Fall",
            owner_email="moussa@example.com",
            img_prinicipal_url="http://picsum.photos/200",

            owner_tel="761234567",
            event_cat="Musique",
            start_date=datetime(2026, 11, 5, 20, 0),
            end_date=datetime(2026, 11, 5, 23, 30),
            min_price=15000,
            is_free=False,
            is_online=False,
            description="Une grande soirée musicale avec plusieurs artistes sénégalais.",
            lieux="Grand Théâtre, Dakar"
        ),

        CreateEvent(
            name="Startup Networking",
            owner_name="Awa Ba",
            owner_email="awa@example.com",
            img_prinicipal_url="http://picsum.photos/200/100",

            owner_tel="701234567",
            event_cat="Business",
            start_date=datetime(2026, 10, 20, 14, 0),
            end_date=datetime(2026, 10, 20, 18, 0),
            min_price=0.0,
            is_free=True,
            is_online=False,
            description="Rencontre entre entrepreneurs, investisseurs et développeurs.",
            lieux="CICAD, Diamniadio"
        ),

        CreateEvent(
            name="Football Tournament",
            owner_name="Ibrahima Sarr",
            owner_email="ibrahima@example.com",
            img_prinicipal_url="http://picsum.photos/200/340",

            owner_tel="751234567",
            event_cat="Sport",
            start_date=datetime(2026, 11, 12, 8, 0),
            end_date=datetime(2026, 11, 12, 18, 0),
            min_price=3000,
            is_free=False,
            is_online=False,
            description="Tournoi de football amateur réunissant plusieurs équipes.",
            lieux="Stade de l'Amitié, Dakar"
        ),

        CreateEvent(
            name="Conférence Intelligence Artificielle",
            owner_name="Mariama Sow",
            owner_email="mariama@example.com",
            img_prinicipal_url="http://picsum.photos/200/300",

            owner_tel="791234567",
            event_cat="IA",
            start_date=datetime(2026, 12, 1, 9, 0),
            end_date=datetime(2026, 12, 1, 17, 0),
            min_price=7500,
            is_free=False,
            is_online=True,
            description="Conférence sur les applications modernes de l'intelligence artificielle.",
            lieux="En ligne"
        ),

        CreateEvent(
            name="Open Source Meetup",
            owner_name="Cheikh Diouf",
            owner_email="cheikh@example.com",
            img_prinicipal_url="http://picsum.photos/200",

            owner_tel="771987654",
            event_cat="Informatique",
            start_date=datetime(2026, 10, 25, 15, 0),
            end_date=datetime(2026, 10, 25, 18, 0),
            min_price=0.0,
            is_free=True,
            is_online=False,
            description="Meetup autour des logiciels libres et des projets open source.",
            lieux="UCAD, Dakar"
        ),

        CreateEvent(
            name="Digital Marketing Masterclass",
            owner_name="Ndeye Seck",
            owner_email="ndeye@example.com",
            img_prinicipal_url="http://picsum.photos/200/140",
            owner_tel="781987654",
            event_cat="Marketing",
            start_date=datetime(2026, 11, 20, 9, 0),
            end_date=datetime(2026, 11, 20, 17, 0),
            min_price=12000,
            is_free=False,
            is_online=True,
            description="Masterclass consacrée aux stratégies modernes de marketing digital.",
            lieux="En ligne"
        ),

        CreateEvent(
            name="Art Exhibition Dakar",
            owner_name="Oumar Kane",
            owner_email="oumar@example.com",
            img_prinicipal_url="http://picsum.photos/200/150",

            owner_tel="761987654",
            event_cat="Art",
            start_date=datetime(2026, 12, 10, 10, 0),
            end_date=datetime(2026, 12, 15, 19, 0),
            min_price=2000,
            is_free=False,
            is_online=False,
            description="Exposition présentant les œuvres de plusieurs artistes contemporains.",
            lieux="Musée des Civilisations Noires, Dakar"
        ),

        CreateEvent(
            name="Free Coding Meetup",
            owner_name="Samba Gueye",
            owner_email="samba@example.com",
            img_prinicipal_url="http://picsum.photos/200/150",
            owner_tel="701987654",
            event_cat="Programmation",
            start_date=datetime(2026, 12, 20, 10, 0),
            end_date=datetime(2026, 12, 20, 15, 0),
            min_price=0.0,
            is_free=True,
            is_online=True,
            description="Session gratuite de programmation et d'échange entre développeurs.",
            lieux="En ligne"
        ),
    ]


    for event in events:
        create_event(event,session)

    events=get_all_events(session)
    #event=get_one_event(bad_id,session)
    #print(event)