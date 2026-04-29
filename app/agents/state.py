from typing import TypedDict, List, Dict, Any, Optional

class GraphState(TypedDict):
    report_id: str
    pdf_url: str
    parsed_text: str
    extracted_metrics: List[Dict[str, Any]]
    confidence_score: float
    analysis_insights: str
    trend_comparison: Dict[str, Any]
    errors: List[str]
    iteration_count: int
    final_summary: str
    send_to_human: bool
    recipient_email: str
    export_path: Optional[str]
