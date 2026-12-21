from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import engine
from app.events.event_interface import CreateCategoriesReservation, CreateEvent
from app.model import CategorieReservation, Event





def get_by_id(event_id: str,session:Session) -> Event | None:
        stmt = (
            select(Event)
            .where(Event.id == event_id)
            .options(selectinload(Event.categories))
        )
        return session.scalars(stmt).first()


class EventRepo:

    def __init__(self, session: Session):
        self.session = session

    # ---------- READ ----------
    def getAll(self) -> list[Event]:
        stmt = select(Event).options(selectinload(Event.categories))
        return self.session.scalars(stmt).all()

    def getById(self, event_id: str) -> Event | None:
        stmt = (
            select(Event)
            .where(Event.id == event_id)
            .options(selectinload(Event.categories))
        )
        return self.session.scalars(stmt).first()

    # ---------- CREATE ----------
    def createOne(self, event: CreateEvent) -> Event:
        event_one = Event(
            **event.model_dump(exclude={"categories"}),
            min_price=event.computed_min_price,
        )
        event_one.categories = [
            CategorieReservation(**c.model_dump()) for c in event.categories
        ]

        try:
            self.session.add(event_one)  # categories are cascaded
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

        self.session.refresh(event_one)
        return event_one

    def create_categories_reservation(
        self, category: CreateCategoriesReservation
    ) -> CategorieReservation:
        event = self.getById(category.event_id)
        if event is None:
            raise ValueError(f"Event {category.event_id} not found")

        if any(c.label.strip().lower() == category.label.strip().lower()
               for c in event.categories):
            raise ValueError(f"Category '{category.label}' already exists for this event")

        new_cat = CategorieReservation(**category.model_dump())

        try:
            self.session.add(new_cat)
            # keep the event's min_price consistent
            if event.categories:
                event.min_price = min(new_cat.price, *(c.price for c in event.categories))
            else:
                event.min_price = new_cat.price
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

        self.session.refresh(new_cat)
        return new_cat


if __name__ == "__main__":
    
    with Session(engine) as session:
        repo = EventRepo(session)

        events = [
            CreateEvent(
                name="Dakar Jazz Night",
                owner_name="DevHack Events",
                owner_email="contact@devhack.sn",
                owner_tel="770000000",
                main_image_url="https://example.com/jazz.jpg",
                description="Une soirée jazz inoubliable au Grand Théâtre avec des artistes locaux et internationaux.",
                lieux="Grand Théâtre, Dakar",
                event_cat="concert",
                is_online=False,
                is_free=False,
                start_date="2027-01-20T20:00:00Z",
                end_date="2027-01-21T01:00:00Z",
                categories=[
                    {"label": "Standard", "price": 5000, "max_to_buy": 10, "number_ticket_available": 300},
                    {"label": "VIP", "price": 15000, "max_to_buy": 5, "number_ticket_available": 50},
                    {"label": "VVIP", "price": 30000, "max_to_buy": 2, "number_ticket_available": 20},
                ],
            ),
            CreateEvent(
                name="Tech Meetup IA Dakar",
                owner_name="DevHack",
                owner_email="meetup@devhack.sn",
                owner_tel="770000001",
                description="Meetup gratuit sur l'intelligence artificielle et le machine learning.",
                lieux="Zoom",
                event_cat="conference",
                is_online=True,
                is_free=True,
                start_date="2027-01-10T18:00:00Z",
                end_date="2027-01-10T21:00:00Z",
                categories=[
                    {"label": "Gratuit", "price": 0, "max_to_buy": None, "number_ticket_available": None},
                ],
            ),
            CreateEvent(
                name="Festival Street Food Dakar",
                owner_name="Teranga Events",
                owner_email="info@teranga-events.sn",
                owner_tel="770000002",
                main_image_url="https://example.com/streetfood.jpg",
                description="Deux jours de découvertes culinaires : thieboudienne, yassa, brochettes et créations de jeunes chefs.",
                lieux="Place du Souvenir Africain, Dakar",
                event_cat="festival",
                is_online=False,
                is_free=False,
                start_date="2027-02-06T11:00:00Z",
                end_date="2027-02-07T23:00:00Z",
                categories=[
                    {"label": "Entrée simple", "price": 2000, "max_to_buy": 8, "number_ticket_available": 1000},
                    {"label": "Pass 2 jours", "price": 3500, "max_to_buy": 8, "number_ticket_available": 500},
                ],
            ),
            CreateEvent(
                name="Match de Gala Basket",
                owner_name="Dakar Sports",
                owner_email="contact@dakarsports.sn",
                owner_tel="770000003",
                description="Match de gala entre les meilleures équipes de la région.",
                lieux="Dakar Arena, Diamniadio",
                event_cat="sport",
                is_online=False,
                is_free=False,
                start_date="2027-03-14T17:00:00Z",
                end_date="2027-03-14T20:00:00Z",
                categories=[
                    {"label": "Tribune", "price": 3000, "max_to_buy": 6, "number_ticket_available": 2000},
                    {"label": "Tribune VIP", "price": 10000, "max_to_buy": 4, "number_ticket_available": 200},
                ],
            ),
            CreateEvent(
                name="Atelier Python pour Débutants",
                owner_name="DevHack Academy",
                owner_email="academy@devhack.sn",
                owner_tel="770000004",
                description="Initiation pratique à Python : variables, fonctions, et premiers scripts de data.",
                lieux="Sonatel Academy, Dakar",
                event_cat="formation",
                is_online=False,
                is_free=False,
                start_date="2027-02-20T09:00:00Z",
                end_date="2027-02-20T17:00:00Z",
                categories=[
                    {"label": "Étudiant", "price": 5000, "max_to_buy": 1, "number_ticket_available": 30},
                    {"label": "Professionnel", "price": 15000, "max_to_buy": 3, "number_ticket_available": 20},
                ],
            ),
        ]

        created_events = []

        for event_data in events:
            event = repo.createOne(event_data)
            created_events.append(event)

            print(f"Created event: {event.name}")
            print(event.categories)

        print(f"\nTotal events created: {len(created_events)}")


        print(len(repo.getAll()), "events in DB")