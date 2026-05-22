from sqlalchemy import Column, Integer, String, Text, DateTime
from database import Base
import datetime

class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, index=True)
    website = Column(String)
    industry = Column(String, nullable=True)
    score = Column(Integer, default=0)
    status = Column(String, default="new")

class OutreachMessage(Base):
    __tablename__ = "outreach_messages"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, index=True)
    message = Column(Text)
    channel = Column(String, default="email")
    sent_at = Column(DateTime, default=datetime.datetime.utcnow)
    reply_status = Column(String, default="pending")
