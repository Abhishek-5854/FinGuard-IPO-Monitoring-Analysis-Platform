from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from datetime import datetime
import os

DATABASE_URL = "sqlite+aiosqlite:///./finguard.db"

engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

class IPO(Base):
    __tablename__ = "ipos"
    
    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, index=True)
    company_url = Column(String, nullable=True)
    issue_size = Column(String)
    retail_quota = Column(String, nullable=True)
    price_band = Column(String)
    timeline = Column(String)
    open_date = Column(String, nullable=True)
    close_date = Column(String, nullable=True)
    status = Column(String)
    ipo_type = Column(String, default="Mainboard")
    gmp = Column(String, nullable=True)
    listing_gain = Column(String, nullable=True)
    financials = Column(Text, nullable=True)
    gmp_history = Column(Text, nullable=True)
    document_url = Column(String, nullable=True)
    rhp_file_path = Column(String, nullable=True)
    risk_score = Column(Float, nullable=True)
    ai_analysis = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)

class RHPFile(Base):
    __tablename__ = "rhp_files"
    
    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, index=True)
    file_path = Column(String)
    file_size = Column(Integer, nullable=True)
    download_date = Column(DateTime, default=datetime.now)
    source_url = Column(String, nullable=True)

class AuditReport(Base):
    __tablename__ = "audit_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, index=True)
    risk_score = Column(Float)
    confidence = Column(Float)
    summary = Column(Text)
    pros = Column(Text)  # JSON string
    cons = Column(Text)  # JSON string
    created_at = Column(DateTime, default=datetime.now)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session