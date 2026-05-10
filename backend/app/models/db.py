import sqlalchemy
from sqlalchemy import create_engine, Column, String, Float, Date, DateTime, Integer, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime
import os

DATABASE_URL = "sqlite:///./app.db"

engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False, "timeout": 15}
)

# Enable Write-Ahead Logging (WAL) for better concurrency
with engine.connect() as con:
    con.execute(sqlalchemy.text("PRAGMA journal_mode=WAL;"))

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class DBInvoice(Base):
    __tablename__ = "invoices"

    id = Column(String, primary_key=True, index=True)
    client_name = Column(String)
    client_email = Column(String)
    amount_due = Column(Float)
    due_date = Column(Date)
    status = Column(String, default="pending")
    tone_stage = Column(Integer, default=0)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
