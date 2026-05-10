import logging
import sys
import re
from pythonjsonlogger import jsonlogger

class PIIMaskingFormatter(jsonlogger.JsonFormatter):
    def process_log_record(self, log_record):
        # Mask emails
        for key, value in log_record.items():
            if isinstance(value, str) and "@" in value:
                log_record[key] = re.sub(r"(^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$)", "***@***.***", value)
            if key == "to":
                log_record[key] = "***@***.***"
        return super().process_log_record(log_record)

def setup_logger():
    logger = logging.getLogger("invoice_processor")
    logger.setLevel(logging.INFO)
    
    logHandler = logging.StreamHandler(sys.stdout)
    formatter = PIIMaskingFormatter(
        '%(timestamp)s %(level)s %(name)s %(message)s'
    )
    logHandler.setFormatter(formatter)
    
    if not logger.handlers:
        logger.addHandler(logHandler)
        
    return logger

logger = setup_logger()
