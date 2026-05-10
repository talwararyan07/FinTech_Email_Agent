from app.core.celery_app import celery_app
from app.core.logger import logger
from app.agents.escalation_agents import create_email_content
from app.services.email_service import send_email
from app.models.invoice import Invoice
from app.models.db import SessionLocal, DBInvoice

@celery_app.task
def process_invoice_task(invoice_data: dict):
    invoice_id = invoice_data.get("id", "unknown")
    logger.info("Processing invoice", extra={"invoice_id": invoice_id})
    
    db = SessionLocal()
    try:
        invoice = Invoice(**invoice_data)
        db_invoice = db.query(DBInvoice).filter(DBInvoice.id == invoice.id).first()
        
        if invoice.tone_stage == 0:
            logger.info("Invoice not overdue, skipping.", extra={"invoice_id": invoice_id})
            return {"status": "skipped"}
            
        if invoice.tone_stage == 5:
            logger.info("MANUAL REVIEW FLAGGED.", extra={"invoice_id": invoice_id})
            if db_invoice:
                db_invoice.status = "flagged"
                db.commit()
            return {"status": "flagged_for_review"}
            
        email_content = create_email_content(invoice)
        
        if email_content == "MANUAL_REVIEW_REQUIRED":
            if db_invoice:
                db_invoice.status = "flagged"
                db.commit()
            return {"status": "flagged_for_review"}
        
        # In a real system, we'd only mark 'sent' after Resend succeeds
        subject = f"Action Required: Invoice {invoice.id} is Overdue"
        send_email(invoice.client_email, subject, email_content, invoice.id)
        
        # Update Source of Truth
        if db_invoice:
            db_invoice.status = "sent"
            db.commit()
            
        return {"status": "processed", "invoice_id": invoice_id, "tone_stage": invoice.tone_stage}
        
    except Exception as e:
        logger.error("Error in task pipeline", extra={"invoice_id": invoice_id, "error": str(e)})
        return {"status": "failed", "error": str(e)}
    finally:
        db.close()
