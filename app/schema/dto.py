from pydantic import BaseModel
from typing import Optional

class ProcessReportRequest(BaseModel):
    company_name: str
    report_year: int
    report_type: str
    pdf_url: str
    recipient_email: str
    company_ticker: Optional[str] = None
    industry_sector: Optional[str] = None
    fiscal_year_end: Optional[str] = None

class ReportResponse(BaseModel):
    success: bool
    message: str
    report_id: Optional[str] = None
    error_code: Optional[str] = None
