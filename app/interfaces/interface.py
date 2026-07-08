from pydantic import BaseModel, EmailStr
from typing import Dict, List, Optional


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

class BypassEmail(BaseModel):
    email:EmailStr
    number_ticket:int

class BypassConfig(BaseModel):
    ticket_bypasses:List[BypassEmail]=[]

