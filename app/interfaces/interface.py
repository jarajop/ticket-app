from pydantic import BaseModel, EmailStr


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


