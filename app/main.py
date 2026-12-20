from fastapi import FastAPI,Request,Form,HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from fastapi.responses import RedirectResponse  #  Add this import at the top
import os
import httpx
import datetime

from app.reservations.reservation_interface import PaymentDto
from .database import  engine
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from fastapi import Query
import yaml
from dotenv import load_dotenv
from httpx import Headers
from pydantic import BaseModel, EmailStr
from fastapi.staticfiles import StaticFiles
from .model import Event ,Client,Ticket,Reservation  # Assuming standard pathing

from fastapi.middleware.cors import CORSMiddleware
from .services.qr import verify_qr_payload
from .services.ticket_service import create_and_send_ticket,process_ticket_delivery

from .interfaces.interface import BypassEmail,BypassConfig
from .services.bypass import get_ticket_bypass_dict,update_bypass_yaml
from sqlmodel import SQLModel
import uuid
from app.events.event_controllers_api import router as event_router
from app.reservations.reservation_controllers  import router as reservation_router
from app.callback.callback_controller  import router as callback_router


load_dotenv()


app= FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
session = Session(engine)
app.include_router(event_router)
app.include_router(reservation_router)
app.include_router(callback_router)


app.mount("/static", StaticFiles(directory="templates/static"), name="static")

BASE_DIR=Path(__file__).resolve().parent.parent
print(BASE_DIR)
templates=Jinja2Templates(directory=BASE_DIR/"templates")

# ── Config ───────────────────────────────────────────────────────────────────

SENEPAY_API_KEY  = os.getenv("SENEPAY_API_KEY", "VOTRE_CLE_API")
print(SENEPAY_API_KEY)
SENEPAY_BASE_URL=os.getenv("SENEPAY_BASE_URL")
SENEPAY_API_SECRET=os.getenv("SENEPAY_API_SECRET", "secret ket")
MAX_TICKET=int(os.getenv("MAX_TICKET",250))
MAX_TO_BUY=int(os.getenv("MAX_TO_BUY",15))

FRAIS=int(os.getenv("FRAIS",300))
#print(MAX_TICKET)

APP_BASE_URL    = os.getenv("APP_BASE_URL", "http://localhost:8000")   # ton domaine en prod
TICKET_PRICE    = int(os.getenv("TICKET_PRICE", "100"))               # FCFA
print(TICKET_PRICE)
TICKET_EVENT    = os.getenv("TICKET_EVENT", "Événement - Dakar 2025")
QRCODE_SECRET   =os.getenv("QRCODE_SECRET")

# ── fin Config ───────────────────────────────────────────────────────────────────

class TicketInterface(BaseModel):
    nom: str
    prenom: str
    email: EmailStr
    number_ticket: int

class ClientInterface(BaseModel):
    nom: str
    prenom: str
    email: EmailStr
    phone: str

class VerifyTicketRequest(BaseModel):
    qr_data: str
    
#Base.metadata.drop_all(bind=engine)


@app.on_event("startup")
def on_startup():
    print("database init")
    #SQLModel.metadata.drop_all(bind=engine)
    SQLModel.metadata.create_all(bind=engine)
    
 
@app.get("/",response_class=HTMLResponse)
def read_root(request:Request):
    return templates.TemplateResponse(
        name="index.html",
        request=request,
        context={
        "event":"TICKET_APP",
        "price":TICKET_PRICE,
        "total_price":TICKET_PRICE+FRAIS,
        "MAX_TO_BUY":MAX_TO_BUY
        })


@app.post("/paying")
async def pay(
    request: Request,
    prenom: str = Form(...),
    nom: str = Form(...),
    email: str = Form(...),
    phone1: str = Form(...),
    countryCode: str = Form(...),
    number_of_ticket: int = Form(...)
):
    phone = f"{countryCode}{phone1}"
    
    # Enforce safe upper thresholds per request
    if number_of_ticket < 1 or number_of_ticket > MAX_TO_BUY:
        return templates.TemplateResponse(
                name="error.html",
                request=request,
                context={
                    "message": f"Action refusée. Vous ne  pouvez  qu'acheter entre 1 et 15 tickets maximum"
                }
            ) 

    frais=FRAIS       
    if number_of_ticket >=5:
        frais=100

    amount=number_of_ticket*(TICKET_PRICE+frais)


    #amount=200
    # Single isolated session scope context manager for the request lifecycle
    with Session(engine) as session:
        
        # 1. Check if the Client already exists
        stmt = select(Client).where(Client.phone == phone)
        client = session.scalars(stmt).one_or_none()

        
        if client:

            if client.email!=email:
                client.email=email
            # Check ticket ceiling limitations for returning consumers
            if (client.tickets_bought_count + number_of_ticket) > MAX_TO_BUY:
                return templates.TemplateResponse(
                name="error.html",
                request=request,
                context={
                    "message": f"Action refusée. Vous possédez déjà {client.tickets_bought_count} tickets. Le maximum autorisé est {MAX_TO_BUY}."
                }
            )
        else:
            # Initialize a new entity if missing from database records
            client = Client(
                id=str(uuid.uuid4()),
                prenom=prenom,
                nom=nom,
                email=email,
                phone=phone,
                tickets_bought_count=0
            )
            session.add(client)
            session.flush() # Syncs record to extract relational primary keys without locking transaction commits

        # 2. Check general venue/event capacity compliance (Cap at MAX_TICKET tickets)
        total_sold = session.scalar(select(func.count(Ticket.id))) or 0
        print(f"{total_sold} ticket was sold")
        if (total_sold + number_of_ticket) > MAX_TICKET:
            remaining = MAX_TICKET - total_sold
            return templates.TemplateResponse(
                name="error.html",
                request=request,
                context={
                    "message":f"Désolé, il ne reste que {remaining} places disponibles pour cet événement."
                }
            )
           

        # 3. Create a unified Order reference tracking payment skips
        order = Reservation(
            id=f"CMD-2026-{uuid.uuid4().hex[:8].upper()}",
            client_id=client.id,
            ticket_count=number_of_ticket,
            status="PENDING",
        )
        session.add(order)
        # 4. Generate and associate database tickets in a single fast loop execution

        # Single structural write commit operation for all data entries
        session.commit()

        headers = {
        "Content-Type": "application/json",
        "X-Api-Key": SENEPAY_API_KEY,
        "X-Api-Secret": SENEPAY_API_SECRET,
        }   
        payload={
            "amount": amount,
            "currency": "XOF",
            "countryCode": "SN",
            "operator": "wave",
            "customerPhone":phone,
            "customerName":f"{prenom} {nom}",
            "orderId": order.id,
            "returnUrl": f"{APP_BASE_URL}/success?orderId={order.id}",
            "webhookUrl":f"{APP_BASE_URL}/callback",
            "cancelUrl": f"{APP_BASE_URL}/failed"

        }
        # get the yaml file and transform to dict

        bypass_dict=get_ticket_bypass_dict()
        #print(bypass_dict)


        if email in bypass_dict:
            allow_ticket=bypass_dict[email]
            
            if number_of_ticket > allow_ticket:
                return templates.TemplateResponse(
                    name="error.html",
                    request=request,
                    context={
                        "message":f" le nombre de ticket maximum allouer est {allow_ticket}"
                    }
                )

            await bypass_webhook(order.id)
            #update the yaml file 

            update_bypass_yaml(email,number_of_ticket)

            # Render the custom success template straight to the user's screen
            return templates.TemplateResponse(
                name="succes.html",
                request=request,
                context={
                    "prenom": prenom,
                    "nom": nom,
                    "email": client.email if client else "",
                    "ticket_count": order.ticket_count,
                    "order_id": order.id
                }
            )

    # Trigger delivery processing pipelines asynchronously
    #await process_ticket_delivery(client, generated_tickets, QRCODE_SECRET)
    return await send_order(headers,payload,order.id)



@app.post("/callback")
async def senepay_webhook(request: Request):
    """
    Asynchronous receiver listening for transaction execution updates from SenePay.
    """
    data = await request.json()
    print("Received SenePay Webhook Data:", data)
    
    status = data.get("status")
    order_id = data.get("order_id")
    
    # SenePay usually updates status strings to 'SUCCESS' or 'Completed' upon capturing funds
    if status in ["SUCCESS", "Completed"]:
        with Session(engine) as session:
            # Query order along with its relations via database context lookup
            order = session.get(Order, order_id)
            
            if order and order.status != "Completed":
                # Update status checks safely
                order.status = "Completed"
                order.detail_response_order = data
                
                # Fetch relation models tied directly to the record
                client = order.client
                #generated_tickets = order.tickets
                total_rows = session.scalar(select(func.count(Ticket.id))) or 0
                generated_tickets=[]
                i=0
                for _ in range(order.ticket_count):
                    i=i+1
                    new_ticket = Ticket(
                        id=f"DOP-{uuid.uuid4().hex[:8].upper()}",
                        client_id=client.id,
                        ticket_rank=total_rows+i,
                        order_id=order.id,
                        amount=TICKET_PRICE,
                        created_at=datetime.date.today()
                    )
                    session.add(new_ticket)
                    generated_tickets.append(new_ticket)
                
                # Update consumer allocations safely
                client.tickets_bought_count += order.ticket_count
                session.commit()

                print(f"Order {order_id} successfully paid. Dispatched ticket processing.")
                
                # Trigger background PDF compiling and delivery tracking pipelines
                await process_ticket_delivery(client, generated_tickets, QRCODE_SECRET)

                # Reload the order components inside a clean session scope
                                
                # 🚀 3. Third Phase: If the email sends without errors, mark all tickets as SENT
                print(f"Email successfully delivered. Marking tickets as sent...")
                for ticket in order.tickets:
                    ticket.sent_at = datetime.datetime.now()  # Logs the successful sending date
    
                # Commit the sent_at timestamp variables to the database
                session.commit()
                print(f"Order {order_id} fully complete. All matching tickets marked as sent.")

            else:
                print(f"Webhook received for order {order_id}, but it was already processed or missing.")

    # Always return an HTTP 200 OK back to SenePay so their system ceases retries
    return {"status": "received"}


@app.post("/callback2")
async def senepay_webhook(request: Request):
    """
    Asynchronous receiver listening for transaction execution updates from SenePay.
    """
    data = await request.json()
    print("Received SenePay Webhook Data:", data)
    
    status = data.get("status")
    order_id = data.get("orderId")
    
    if status in ["SUCCESS", "Completed"]:
        # 1. First Phase: Validate the payment status in a quick transaction block
        with Session(engine) as session:
            order = session.get(Order, order_id)
            
            if not order:
                print(f"Webhook Error: Order {order_id} not found in database.")
                return {"status": "error", "message": "Order not found"}
                
            if order.status == "Completed":
                print(f"Order {order_id} was already completed. Skipping redundancy.")
                return {"status": "received"}
                
            # Update order payment state logs
            order.status = "Completed"
            order.detail_response_order = data
            
            # Increment the cumulative historical ticket counter for the returning client
            if order.client:
                order.client.tickets_bought_count += order.ticket_count
                
            session.commit()
            print(f"Payment verified for order {order_id}. Initializing delivery...")

        # 2. Second Phase: Isolate network API tasks outside the initial transaction lock
        try:
            with Session(engine) as delivery_session:
                # Reload the order components inside a clean session scope
                db_order = delivery_session.get(Order, order_id)
                
                # Run the PDF compilation and Resend email transmission pipeline
                await process_ticket_delivery(db_order.client, db_order.tickets, QRCODE_SECRET)
                
                # 🚀 3. Third Phase: If the email sends without errors, mark all tickets as SENT
                print(f"Email successfully delivered. Marking tickets as sent...")
                for ticket in db_order.tickets:
                    ticket.sent_at = datetime.date.today()  # Logs the successful sending date
                
                # Commit the sent_at timestamp variables to the database
                delivery_session.commit()
                print(f"Order {order_id} fully complete. All matching tickets marked as sent.")
                
        except Exception as email_error:
            # If Resend fails or an invalid email bounces, catch it gracefully here
            print(f"🚨 Email Delivery Failure for Order {order_id}: {str(email_error)}")
            
            # Optional: Log the error state on the order so you can easily retry sending later
            with Session(engine) as failure_session:
                failed_order = failure_session.get(Order, order_id)
                if failed_order:
                    failed_order.status = "Delivery_Failed"
                    failure_session.commit()

    # Always return a 200 OK wrapper response back to SenePay
    return {"status": "received"}

async def send_order(headers: dict, payload: PaymentDto) -> RedirectResponse:
    """
    Dispatches the initialization request to SenePay, logs the response payload,
    and returns a browser redirection directive.
    """
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            # Send payload to SenePay API endpoint
            resp = await client.post(PAYMENT_APP_BASE_URL, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()

            # Persist SenePay's initial response logs into the Order record
            with Session(engine) as session:
                db_order = session.get(Order, order_id)
                if db_order:
                    db_order.details = data
                    session.commit()

            # If setup was accepted, redirect the user directly to Wave's gateway
            if data.get("statut") is True and data.get("redirectUrl"):
                return RedirectResponse(url=data["redirectUrl"], status_code=303)
            
            # If SenePay rejected the initiation payload
            raise HTTPException(status_code=400, detail=f"SenePay Gateway Rejected Request: {data}")

        except httpx.HTTPStatusError as exc:
            raise HTTPException(status_code=502, detail=f"SenePay Gateway Connection Error: {exc.response.text}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Internal Order Initialization Failure: {str(e)}")

@app.post("/send_ticket")
async def send_ticket_to_mail(ticket_payload: TicketInterface):
    """Call this once payment (Wave / Orange Money) is confirmed, same
    spot where your other project handles the IPN callback."""
    return  await create_and_send_ticket(
        nom=ticket_payload.nom,
        prenom=ticket_payload.prenom,
        email=ticket_payload.email,
        number_ticket=ticket_payload.number_ticket,
        QRCODE_SECRET=QRCODE_SECRET,
    )
    #return {"numero": ticket.numero, "numero_format": ticket.numero_format, "status": "sent"}

@app.post("/calculate-total", response_class=HTMLResponse)
async def calculate_total(request: Request, number_of_ticket: int = Form(1)):
    # Safely constrain the quantity
    frais=FRAIS
    if number_of_ticket >=5:
        frais=100
    quantity = max(1, min(number_of_ticket, MAX_TO_BUY))
    frais_total=quantity * frais
    total_price = quantity * (TICKET_PRICE+frais)
    #print(total_price)
    
    # Return just the raw HTML fragment that replaces the target element
    return f"""
    <div class="flex justify-between text-sm text-gray-600">
      <span>Prix ({quantity} billet{'s' if quantity > 1 else ''})</span>
      <span>{TICKET_PRICE * quantity:,} FCFA</span>
    </div>
    <div class="flex justify-between text-sm text-gray-600">
      <span>Frais</span>
      <span class="text-green-600 font-medium">{frais_total} FCFA</span>
    </div>
    <div class="flex justify-between text-base font-bold text-gray-900 pt-2 border-t border-gray-200">
      <span>Total</span>
      <span class="text-indigo-600">{total_price:,} FCFA</span>
    </div>
    """



@app.get("/success")
async def payment_success_page(
    request: Request, 
    orderId: str = Query(..., alias="orderId")  # Captures ?orderId= from the URL query string
):
    """
    Renders the beautiful final confirmation screen to the user 
    after they return from the SenePay gateway interface.
    """
  
    with Session(engine) as session:
        # Fetch the order from the database using the ID returned by SenePay
        order = session.get(Order, orderId)
        
        if not order:
            # Fallback error if the order reference got manipulated or deleted
            return templates.TemplateResponse(
                name="error.html",
                request=request,
                context={"message": "Commande introuvable. Veuillez contacter le support si vous avez été débité. numero: +221776629721"}
            )
            
        # Extract the client details using the relationship link
        client = order.client
        prenom = client.prenom if  client else "Cher client"
        nom = client.nom

        # Render the custom success template straight to the user's screen
        return templates.TemplateResponse(
            name="succes.html",
            request=request,
            context={
                "prenom": prenom,
                "nom": nom,
                "email": client.email if client else "",
                "ticket_count": order.ticket_count,
                "order_id": order.id
            }
        )

@app.get("/failed")
async def payment_failed_page(
    request: Request, 
    orderId: str = Query(..., alias="orderId")  # Captures ?orderId= from the URL query string
):
    """
    Renders the beautiful final confirmation screen to the user 
    after they return from the SenePay gateway interface.
    """
    with Session(engine) as session:
        # Fetch the order from the database using the ID returned by SenePay
        order = session.get(Order, orderId)
        
        if not order:
            # Fallback error if the order reference got manipulated or deleted
            return templates.TemplateResponse(
                name="error.html",
                request=request,
                context={"message": "Commande introuvable. Veuillez contacter le support si vous avez été débité."}
            )
        
    return templates.TemplateResponse(
                name="error.html",
                request=request,
                context={"message": "la command n'est pas passer"}
    )


async def bypass_webhook(order_id:str):
  
    with Session(engine) as session:
        # Query order along with its relations via database context lookup
        order = session.get(Order, order_id)
        
        if order and order.status != "Completed":
            # Update status checks safely
            order.status = "Completed"
            order.detail_response_order = {"message":"ce billet a été générer sans payer","cause":"bad email apres avoir payer"}
            
            # Fetch relation models tied directly to the record
            client = order.client
            #generated_tickets = order.tickets
            total_rows = session.scalar(select(func.count(Ticket.id))) or 0
            generated_tickets=[]
            i=0
            for _ in range(order.ticket_count):
                i=i+1
                new_ticket = Ticket(
                    id=f"DOP-{uuid.uuid4().hex[:8].upper()}",
                    client_id=client.id,
                    ticket_rank=total_rows+i,
                    order_id=order.id,
                    amount=TICKET_PRICE,
                    created_at=datetime.date.today()
                )
                session.add(new_ticket)
                generated_tickets.append(new_ticket)
            
            # Update consumer allocations safely
            client.tickets_bought_count += order.ticket_count
            session.commit()

            print(f"Order {order_id} successfully paid. Dispatched ticket processing.")
            
            # Trigger background PDF compiling and delivery tracking pipelines
            await process_ticket_delivery(client, generated_tickets, QRCODE_SECRET)

            # Reload the order components inside a clean session scope
                            
            # 🚀 3. Third Phase: If the email sends without errors, mark all tickets as SENT
            print(f"Email successfully delivered. Marking tickets as sent...")
            for ticket in order.tickets:
                ticket.sent_at = datetime.datetime.now()  # Logs the successful sending date

            # Commit the sent_at timestamp variables to the database
            session.commit()
            print(f"Order {order_id} fully complete. All matching tickets marked as sent.")

    # Always return an HTTP 200 OK back to SenePay so their system ceases retries                    