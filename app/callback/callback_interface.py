

from enum import Enum

from sqlmodel import SQLModel

from app.reservations.reservation_interface import Operator


class TransactionStatusEnum(Enum):
    SUCCESS="SUCCESS"
    PENDING="PENDING"
    FAILED="FAILED"


class  TransactionCallBack(SQLModel):
    reference:str
    status:TransactionStatusEnum   
    amount:float
    operator:Operator       
    providerTxId:str


