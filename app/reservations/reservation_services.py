from fastapi import HTTPException, status
from fastapi.responses import RedirectResponse
import httpx
from sqlmodel import UUID, col, select, func
import uuid

from sqlmodel import Session

from app.model import CategorieReservation, Ticket
from app.reservations.reservation_interface import ReservationDto, ReservationMethod,PaymentDto, ReservationStatus
from app.model import Event ,Client, Reservation, Ticket  # Assuming standard pathing

import os

SENEPAY_API_KEY  = os.getenv("SENEPAY_API_KEY", "VOTRE_CLE_API")

FRAIS=int(os.getenv("FRAIS",300))
#print(MAX_TICKET)

APP_BASE_URL    = os.getenv("APP_BASE_URL", "http://localhost:8000")   # ton domaine en prod
QRCODE_SECRET   =os.getenv("QRCODE_SECRET")
RESERVATION_URL= "http://localhost:8000/api/v1/reservation"


FRONT_URL = "http://localhost:4200"            # must be reachable by the customer
PUBLIC_API_URL = "https://abc123.ngrok.app"  # public HTTPS URL of this FastAPI
PAYMENT_URL = "http://localhost:8080/payment/merchantCashIn"

async def create_reservation(reservation:ReservationDto,session:Session):
    # get the event
    category = session.get(CategorieReservation,reservation.categoryId)
    event = session.get(Event,reservation.eventId)

    assert event is not None
    assert category is not None

    #check the number of ticket max to buy
    print("=========== reservation service=============")
    if(category.max_to_buy):
        nbre_max_tickets(reservation,category)

    #check if the number restant of tickets is ok
    if (category.number_ticket_available):
        check_number_ticket_available(reservation,category,session)

    #save the clients information
    client=handle_client(reservation,session)

    order=create_order(reservation,category,client,session)

    print("==================here the order======")
    print(order)
    assert order.id is not None

    #client_exception(reservation)


    # 6. Payment provider payload
    headers = {
        "Content-Type": "application/json",
    }
    
    payment_dto = PaymentDto(
        firstName=reservation.firstName,
        lastName=reservation.lastName,
        amount=reservation.amount,
        countryCode=reservation.countryCode,
        phone=reservation.phone,
        currency=reservation.currency,
        operator=reservation.methodPayment,
        reservationMethod=reservation.reservationMethod,
        callbackSuccessUrl=f"{FRONT_URL}/booking-success?order={order.id}",
        callbackCancelUrl=f"{FRONT_URL}/checkout/cancel?order={order.id}",
        callbackUrl=f"{PUBLIC_API_URL}/api/v1/reservation/callback",   
        reference=f"{order.id}",
    )

    return  await send_order(order.id, payment_dto, session)




async def send_order(order_id:str,payload:PaymentDto,session:Session):
    """
    Send the reservation order to the payment app
    """
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
                # Send payload to SenePay API endpointreservation_id
                resp = await client.post("http://localhost:8080/payment/merchantCashIn", json=payload.model_dump(mode="json", exclude_none=True))
                resp.raise_for_status()
    except httpx.HTTPStatusError as e:
        raise HTTPException(502, detail=f"Payment service error: {e.response.text}")
    except httpx.RequestError:
        raise HTTPException(503, detail="Payment service unreachable")

    data = resp.json()
    order = session.get(Reservation, order_id)
    assert order is not None
    order.details = data          # keeps qrId, validFor, etc.
    session.add(order)
    session.commit()

    # we return on the front the result 
    return {
        "reference": order_id,
        "deepLink": data["deepLink"],
        "deepLinks": data.get("deepLinks"),
        "qrCode": data["qrCode"],
        "qrId": data["qrId"],
        "validity": data["validity"],
    }

        

def nbre_max_tickets(reservation:ReservationDto,event:CategorieReservation):
    assert event.max_to_buy is not None
    if reservation.numberOfTicket < 1 or reservation.numberOfTicket > event.max_to_buy:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Action refusée. Vous ne pouvez qu'acheter entre 1 et {reservation.eventMaxTicketBuyableByClient} tickets maximum."
        )

def check_number_ticket_available(reservation: ReservationDto, event: CategorieReservation, session: Session) -> None:
    # 1. Explicitly handle optional maxTicketAvailable instead of using `assert`
    if event.number_ticket_available is None:
        return

    # 2. Filter tickets specifically by event.id
    stmt = select(func.count(col(Ticket.id))).where(Ticket.event_id == event.id)

    # Optional: Filter out cancelled/invalid tickets if applicable
    # stmt = stmt.where(Ticket.status != "CANCELLED")

    total_sold = session.scalar(stmt) or 0

    if (total_sold + reservation.numberOfTicket) > event.number_ticket_available:
        remaining = max(0, event.number_ticket_available - total_sold)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Désolé, il ne reste que {remaining} places disponibles pour"
                " cet événement."
            ),
        )
        

def handle_client(reservation: ReservationDto, session: Session) -> Client:
    # 1. Fetch and validate event existence early (Returns 404 instead of crashing with 500)
    event = session.get(Event, reservation.eventId)
    print("=============== THE EVENT===========")
    print(event)
    category = session.get(CategorieReservation,reservation.categoryId)
    print("=============== THE CATEGORY===========")
    print(category)

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Événement non trouvé.",
        )

    formatted_phone = f"{reservation.countryCode}{reservation.phone}"

    # 2. Find existing client by phone
    stmt = select(Client).where(Client.phone == formatted_phone)
    client = session.exec(stmt).one_or_none()

    if client:
        # Update email if changed
        if client.email != reservation.email:
            client.email = reservation.email
    else:
        # Check email conflict before creating a new client
        email_stmt = select(Client).where(Client.email == reservation.email)
        if session.exec(email_stmt).one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    f"L'adresse email {reservation.email} est déjà associée à"
                    " un utilisateur. Veuillez changer d'adresse mail."
                ),
            )

        # Save formatted_phone (with country code)
        client = Client(
            first_name=reservation.firstName,
            last_name=reservation.lastName,
            email=reservation.email,
            phone=formatted_phone,
            tickets_bought_count=0,
        )
        session.add(client)

    # 3. Validate ticket limit for BOTH new and existing clients
    assert category is not None
    if category.max_to_buy:
        total_requested = client.tickets_bought_count + reservation.numberOfTicket
        if total_requested > category.max_to_buy:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Action refusée. Vous possédez déjà"
                    f" {client.tickets_bought_count} tickets. Le maximum autorisé"
                    f" est {category.max_to_buy}."
                ),
            )

    # 4. Commit changes (persists both new clients and email updates)
    session.commit()
    session.refresh(client)

    return client

def create_order(reservationdto:ReservationDto,category:CategorieReservation,client:Client,session:Session):
    assert client.id is not None
    # 4. Create Order
    reservation = Reservation(
        client_id=client.id,
        number_of_tickets=reservationdto.numberOfTicket,
        status=ReservationStatus.PENDING,
        event_id=reservationdto.eventId,
        categorie_id=reservationdto.categoryId,
        unit_price=category.price,
        total_amount=reservationdto.amount
    )
    session.add(reservation)
    session.commit()
    session.refresh(reservation)

    return reservation



async def client_exception(reservation:ReservationDto):
    return 
    # 5. Handle bypass rules or payment redirection payload
    bypass_dict = get_ticket_bypass_dict()

    if email in bypass_dict:
        allow_ticket = bypass_dict[email]

        if number_of_ticket > allow_ticket:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Le nombre de tickets maximum alloué est {allow_ticket}."
            )

        await bypass_webhook(order.id)
        update_bypass_yaml(email, number_of_ticket)

        return {
            "status": "bypassed",
            "message": "Réservation effectuée avec succès.",
            "data": {
                "prenom": prenom,
                "nom": nom,
                "email": client.email,
                "ticket_count": order.ticket_count,
                "order_id": order.id
            }
        }