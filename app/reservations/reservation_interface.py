from typing import Optional

from sqlmodel import Field, SQLModel
from enum import Enum
class PaymentCurrency(Enum):
    XOF="XOF"
    EUR="EUR"

class PaymentMethod(Enum):
    WAVE="WAVE"
    ORANGE_MONEY="ORANGE_MONEY"

class ReservationMethod(Enum):
    MOBILE_MONEY="MOBILE_MONEY"
    CARTE="CARTE"
    SUR_PLACE="SUR_PLACE"

class Reservation(SQLModel):
    firstName: str 
    lastName: str 
    amount:int
    currency:PaymentCurrency
    email: str 
    phone: str 
    countryCode: str 
    numberOfTicket: int
    methodPayment: PaymentMethod 
    reservationMethod:ReservationMethod 
    eventId: int
    eventMaxTicketAvailable: Optional[int]=None
    eventMaxTicketBuyableByClient: Optional[int]=None

class PaymentDto(SQLModel):
    firstName: str
    lastName: str
    amount: int
    countryCode: str
    phone: str
    currency: PaymentCurrency 
    paymentMethod: PaymentMethod
    reservationMethod: ReservationMethod
    callbackSuccessUrl:str 
    callbackCancelUrl:str
    callbackUrl:str
    reference:str

    


















       