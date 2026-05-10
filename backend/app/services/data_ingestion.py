import pandas as pd
from typing import List
from app.models.invoice import Invoice
from app.core.logger import logger

def read_parquet_invoices(file_path: str) -> List[Invoice]:
    """Reads a parquet file and validates it into Pydantic models."""
    try:
        df = pd.read_parquet(file_path)
        invoices = []
        for _, row in df.iterrows():
            try:
                data = row.to_dict()
                if pd.notnull(data.get('due_date')):
                    data['due_date'] = pd.to_datetime(data['due_date']).date()
                
                invoice = Invoice(**data)
                invoices.append(invoice)
            except Exception as e:
                logger.error("Failed to parse invoice row", extra={"row_id": data.get("id"), "error": str(e)})
        
        logger.info("Successfully loaded invoices", extra={"count": len(invoices)})
        return invoices
    except Exception as e:
        logger.error("Failed to read parquet file", extra={"file_path": file_path, "error": str(e)})
        raise
