
from fastapi import BackgroundTasks, HTTPException

from fastapi import APIRouter, Depends, Request
from sqlmodel import Session

from app.callback.callback_interface import TransactionCallBack
from app.callback.callback_service import handle_ticket_generation, update_reservation, verify
from app.database import get_db


router=APIRouter(
    prefix="/api/v1/reservation"
)

@router.post("/callback")
async def orange_callback(request: Request,background_task:BackgroundTasks, session: Session = Depends(get_db)):
    raw = await request.body()
    print("=================THE CALL BACK  CONTROLLER WAS HIT====================================")
    #callback_service.check_signature()
    # 1. verify the signature using the headers described in Orange's "Callbacks" chapter
    print("==================HERE THE CALL BACK HEADER==========================")
    ts= request.headers.get('X-Timestamp')
    signature = request.headers.get('X-Signature')
    if ts !=None and signature !=None:
        verify(raw,ts,signature)
    else:
        raise HTTPException(status_code=404, detail="Signature not found")
   
    # 2. parse the payload, find the order by reference ("order-<id>") or qrId
    transaction_callback = TransactionCallBack.model_validate_json(raw)
    print("=============HERE THE CALL BACK BODY============================")
    print(transaction_callback)
    # 3. idempotently set status PAID / FAILED (callbacks can be retried)
    reservation=update_reservation(transaction_callback,session)
    # 4. generate the tickets if PAID in background mode
    background_task.add_task(handle_ticket_generation,reservation,session)
    
    return {"status": "ok"}  # reply 2xx quickly, or Orange will retry