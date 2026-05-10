import resend
from app.core.config import settings
from app.core.logger import logger

resend.api_key = settings.RESEND_API_KEY

def send_email(to_email: str, subject: str, body: str, invoice_id: str):
    if settings.DRY_RUN:
        logger.info("DRY RUN: Email intercepted.", extra={
            "invoice_id": invoice_id,
            "to": to_email,
            "subject": subject,
            "body": body
        })
        return {"status": "dry_run"}
        
    try:
        response = resend.Emails.send({
            "from": "collections@fintech.test",
            "to": to_email,
            "subject": subject,
            "html": f"<p>{body}</p>"
        })
        logger.info("Email sent successfully", extra={"invoice_id": invoice_id, "response": response})
        return response
    except Exception as e:
        logger.error("Failed to send email", extra={"invoice_id": invoice_id, "error": str(e)})
        raise
