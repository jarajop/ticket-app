from typing import Optional

from sqlmodel import Field, SQLModel
from enum import Enum
class PaymentCurrency(Enum):
    XOF="XOF"
    EUR="EUR"

class Operator(Enum):
    WAVE="WAVE"
    ORANGE_MONEY="ORANGE_MONEY"

class ReservationStatus(str, Enum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"

class ReservationMethod(Enum):
    MOBILE_MONEY="MOBILE_MONEY"
    CARTE="CARTE"
    SUR_PLACE="SUR_PLACE"

class ReservationDto(SQLModel):
    firstName: str 
    lastName: str 
    amount:int
    currency:PaymentCurrency
    email: str 
    phone: str 
    countryCode: str 
    numberOfTicket: int
    methodPayment: Operator 
    reservationMethod:ReservationMethod 
    eventId: str
    categoryId:str
    eventMaxTicketAvailable: Optional[int]=None
    eventMaxTicketBuyableByClient: Optional[int]=None

class ReservationRDTO(SQLModel):
    pass

class PaymentDto(SQLModel):
    firstName: str
    lastName: str
    amount: int
    countryCode: str
    phone: str
    currency: PaymentCurrency 
    operator: Operator
    reservationMethod: ReservationMethod
    callbackSuccessUrl:str 
    callbackCancelUrl:str
    callbackUrl:str
    reference:str

    


















       