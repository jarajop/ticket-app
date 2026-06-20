from fastapi import FastAPI,Request,Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
import os
import httpx
from dotenv import load_dotenv

from httpx import Headers


import uuid
app= FastAPI()
load_dotenv()

BASE_DIR=Path(__file__).resolve().parent
templates=Jinja2Templates(directory=BASE_DIR/"templates")

# ── Config ───────────────────────────────────────────────────────────────────
SENEPAY_API_KEY  = os.getenv("SENEPAY_API_KEY", "VOTRE_CLE_API")
SENEPAY_BASE_URL=os.getenv("SENEPAY_BASE_URL")
SENEPAY_API_SECRET=os.getenv("SENEPAY_API_SECRET", "secret ket")

APP_BASE_URL    = os.getenv("APP_BASE_URL", "http://localhost:8000")   # ton domaine en prod
TICKET_PRICE    = int(os.getenv("TICKET_PRICE", "100"))               # FCFA
TICKET_EVENT    = os.getenv("TICKET_EVENT", "Événement - Dakar 2025")

# 1. Add Middleware to skip the ngrok browser warning
@app.middleware("http")
async def add_ngrok_skip_header(request: Request, call_next):
    response = await call_next(request)
    # Inject the header into every response sent back to the browser
    response.headers["ngrok-skip-browser-warning"] = "any-value"
    return response

@app.get("/",response_class=HTMLResponse)
def read_root(request:Request):
    return templates.TemplateResponse(
        name="index.html",
        request=request,
        context={
        "event":"TICKET_APP",
        "price":2000
        })

@app.post("/paying")
async def pay(
    request:Request,
    name:  str = Form(...),
    email: str= Form(...),
    phone: str =Form(...),
    method: str = Form(...)
):
    method_key=""
    if(method=="wave"):
        operator="wave"
    context={
        "name":name,
        "email":email,
        "phone":phone,
    }
    headers = {
        "Content-Type": "application/json",
        "X-Api-Key": SENEPAY_API_KEY,
        "X-Api-Secret": SENEPAY_API_SECRET,
    }   


    payload={
        "amount": TICKET_PRICE,
        "currency": "XOF",
        "countryCode": "SN",
        "operator": "wave",
        "customerPhone":phone,
        "customerName":name,
        "orderId": "CMD-2026-00123",
        "webhookUrl":"https://abc123.ngrok-free.app/callback"

    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(SENEPAY_BASE_URL,headers=headers, json=payload,timeout=300)
        return resp.json()


@app.post("/callback")
async def senepay_webhook(request: Request):
    # 1. Receive the data sent by SenePay
    data = await request.json()
    print("Received SenePay Webhook Data:", data)
    
    # 2. Extract transaction status and order ID
    status = data.get("status")
    order_id = data.get("orderId")
    
    if status == "SUCCESS":
        # 3. Update your database here! (e.g., generate the ticket, email it to user)
        print(f"Order {order_id} was paid successfully!")
        
    # 4. Always return a 200 OK to SenePay so they know you got the message
    return {"status": "received"}
