from pydantic import BaseModel, Field, field_validator
from datetime import date
from typing import Optional

class Invoice(BaseModel):
    id: str = Field(..., description="Unique identifier for the invoice")
    client_name: str = Field(..., description="Name of the client")
    client_email: str = Field(..., description="Email of the client")
    amount_due: float = Field(..., description="Amount owed")
    due_date: date = Field(..., description="Date the invoice was due")
    status: str = Field(default="pending", description="Current status of the invoice")
    
    @field_validator('amount_due')
    def amount_must_be_positive(cls, v):
        if v < 0:
            raise ValueError('Amount due must be non-negative')
        return v
        
    @property
    def days_overdue(self) -> int:
        return (date.today() - self.due_date).days
        
    @property
    def tone_stage(self) -> int:
        days = self.days_overdue
        if days <= 0:
            return 0 # Not overdue
        elif 1 <= days <= 7:
            return 1 # Stage 1: Polite reminder
        elif 8 <= days <= 14:
            return 2 # Stage 2: Firm follow-up
        elif 15 <= days <= 21:
            return 3 # Stage 3: Urgent warning
        elif 22 <= days <= 30:
            return 4 # Stage 4: Final notice
        else:
            return 5 # Stage 5: Manual review (>30 days)
