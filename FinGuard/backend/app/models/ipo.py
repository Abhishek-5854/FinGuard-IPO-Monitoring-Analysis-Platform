from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum

class DataSource(str, Enum):
    SEBI = "sebi"
    CHITTORGARH = "chittorgarh"
    MERGED = "merged"

class IPODocument(BaseModel):
    company_name: str
    issue_size: str
    price_band: str
    timeline: str
    status: str
    document_url: Optional[str] = None
    risk_score: Optional[float] = None
    ai_analysis: Optional[str] = None
    data_source: DataSource = DataSource.SEBI
    sebi_data: Optional[Dict[str, Any]] = None
    chittorgarh_data: Optional[Dict[str, Any]] = None
    data_mismatches: Optional[List[str]] = None
    open_date: Optional[str] = None
    close_date: Optional[str] = None
    lot_size: Optional[str] = None
    financials: Optional[Dict[str, str]] = None
    gmp_history: Optional[List[Dict[str, str]]] = None
    created_at: datetime = datetime.now()
    updated_at: datetime = datetime.now()

class ScrapingError(BaseModel):
    source: str
    error_type: str
    error_message: str
    company_name: Optional[str] = None
    file_url: Optional[str] = None
    timestamp: datetime = datetime.now()

class NotificationData(BaseModel):
    errors: List[ScrapingError]
    successful_downloads: int
    failed_downloads: int
    data_mismatches: List[str]
    timestamp: datetime = datetime.now()

class AuditReport(BaseModel):
    company_name: str
    risk_score: float
    confidence: float
    summary: str
    pros: List[str]
    cons: List[str]
    created_at: datetime = datetime.now()