from fastapi import FastAPI, BackgroundTasks, Depends, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.core.config import settings
from app.services.data_ingestion import read_parquet_invoices
from app.services.tasks import process_invoice_task
from app.models.db import init_db, get_db, DBInvoice
import os
import json
import redis
from datetime import datetime

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Initialize DB on startup
init_db()

limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="Fintech Invoice AI Backend")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

# Mock API Key Check for unauthorized access mitigation
# In a real system, this would be an OAuth token validation
def verify_api_key(request: Request):
    # Bypassing for this demo UI unless explicitly provided, or you can pass it in headers
    # We will just allow it for now to not break the frontend, but this is the hook for auth
    pass

@app.get("/")
@limiter.limit("10/minute")
def read_root(request: Request):
    return {"message": "Welcome to the Fintech Invoice AI Backend", "dry_run": settings.DRY_RUN}

@app.get("/api/stats", dependencies=[Depends(verify_api_key)])
@limiter.limit("60/minute")
def get_stats(request: Request, db: Session = Depends(get_db)):
    processed = db.query(DBInvoice).filter(DBInvoice.status == "sent").count()
    pending = db.query(DBInvoice).filter(DBInvoice.tone_stage == 5).count()
    return {"status": "ok", "processed_today": processed, "pending_review": pending}

@app.get("/api/invoices", dependencies=[Depends(verify_api_key)])
@limiter.limit("60/minute")
def get_invoices(request: Request, db: Session = Depends(get_db)):
    invoices = db.query(DBInvoice).order_by(DBInvoice.due_date.asc()).all()
    return invoices

from app.models.invoice import Invoice as PydanticInvoice

@app.post("/api/invoices", dependencies=[Depends(verify_api_key)])
@limiter.limit("10/minute")
def create_invoice(request: Request, invoice: PydanticInvoice, db: Session = Depends(get_db)):
    db_invoice = db.query(DBInvoice).filter(DBInvoice.id == invoice.id).first()
    if db_invoice:
        return JSONResponse(status_code=400, content={"error": "Invoice with this ID already exists."})
        
    new_db_invoice = DBInvoice(
        id=invoice.id,
        client_name=invoice.client_name,
        client_email=invoice.client_email,
        amount_due=invoice.amount_due,
        due_date=invoice.due_date,
        status="pending",
        tone_stage=invoice.tone_stage
    )
    db.add(new_db_invoice)
    db.commit()
    
    # Process it immediately
    invoice_dict = json.loads(invoice.model_dump_json()) if hasattr(invoice, 'model_dump_json') else json.loads(invoice.json())
    process_invoice_task.delay(invoice_dict)
    
    return {"status": "success", "message": "Invoice created and queued for processing."}

@app.put("/api/invoices/{invoice_id}/flag", dependencies=[Depends(verify_api_key)])
@limiter.limit("20/minute")
def flag_invoice(request: Request, invoice_id: str, db: Session = Depends(get_db)):
    db_invoice = db.query(DBInvoice).filter(DBInvoice.id == invoice_id).first()
    if not db_invoice:
        return JSONResponse(status_code=404, content={"error": "Invoice not found."})
    
    db_invoice.status = "flagged"
    db_invoice.tone_stage = 5  # Push to manual review stage
    db.commit()
    
    return {"status": "success", "message": f"Invoice {invoice_id} flagged for manual review."}

@app.get("/api/breakdown", dependencies=[Depends(verify_api_key)])
@limiter.limit("60/minute")
def get_breakdown(request: Request, db: Session = Depends(get_db)):
    invoices = db.query(DBInvoice).all()
    stages = [0] * 5
    total_value = 0
    for inv in invoices:
        if 1 <= inv.tone_stage <= 5:
            stages[inv.tone_stage - 1] += 1
        if inv.status != "paid":
            total_value += inv.amount_due
            
    return {
        "stages": stages,
        "total_value": total_value,
        "total_count": len(invoices)
    }

@app.post("/api/trigger-daily-run", dependencies=[Depends(verify_api_key)])
@limiter.limit("2/minute")
def trigger_daily_run(request: Request, db: Session = Depends(get_db)):
    file_path = os.path.join(os.path.dirname(__file__), "..", "data", "sample_invoices.parquet")
    if not os.path.exists(file_path):
         return JSONResponse(status_code=404, content={"error": "Sample data not found."})
         
    invoices = read_parquet_invoices(file_path)
    
    enqueued = 0
    for inv in invoices:
        # Sync to DB (Source of Truth)
        db_invoice = db.query(DBInvoice).filter(DBInvoice.id == inv.id).first()
        if not db_invoice:
            db_invoice = DBInvoice(
                id=inv.id,
                client_name=inv.client_name,
                client_email=inv.client_email,
                amount_due=inv.amount_due,
                due_date=inv.due_date,
                status="pending",
                tone_stage=inv.tone_stage
            )
            db.add(db_invoice)
        else:
            # Update existing
            db_invoice.tone_stage = inv.tone_stage
            db_invoice.status = "pending" # Reset for new run
            
        db.commit()
        
        # Dispatch background task
        invoice_dict = json.loads(inv.model_dump_json()) if hasattr(inv, 'model_dump_json') else json.loads(inv.json())
        process_invoice_task.delay(invoice_dict)
        enqueued += 1
        
    return {"status": "success", "message": f"{enqueued} invoices synced to DB and enqueued."}
