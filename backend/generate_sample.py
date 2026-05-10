import pandas as pd
from datetime import date, timedelta
import os

today = date.today()

data = [
    {"id": "INV-100", "client_name": "Alice Corp", "client_email": "alice@corp.test", "amount_due": 1500.00, "due_date": today + timedelta(days=5)}, # Not due
    {"id": "INV-101", "client_name": "Bob LLC", "client_email": "bob@llc.test", "amount_due": 300.00, "due_date": today - timedelta(days=5)},   # Stage 1
    {"id": "INV-102", "client_name": "Charlie Inc", "client_email": "charlie@inc.test", "amount_due": 4500.00, "due_date": today - timedelta(days=12)}, # Stage 2
    {"id": "INV-103", "client_name": "Delta Co", "client_email": "delta@co.test", "amount_due": 800.00, "due_date": today - timedelta(days=25)},  # Stage 4
    {"id": "INV-104", "client_name": "Echo Ltd", "client_email": "echo@ltd.test", "amount_due": 9500.00, "due_date": today - timedelta(days=45)}, # Manual
]

os.makedirs("data", exist_ok=True)
df = pd.DataFrame(data)
df.to_parquet("data/sample_invoices.parquet", index=False)
print("Sample data generated at data/sample_invoices.parquet")
