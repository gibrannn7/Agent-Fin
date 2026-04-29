from fastapi import APIRouter, BackgroundTasks, Depends
from fastapi.responses import StreamingResponse
from app.schema.dto import ProcessReportRequest, ReportResponse
from app.api.middleware.auth import verify_api_key
from app.agents.orchestrator import fio_graph
from app.services.db import get_db_service, DatabaseService
import json
import asyncio
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

async def stream_workflow(request_data: ProcessReportRequest, report_id: str, db_service: DatabaseService):
    initial_state = {
        "report_id": report_id,
        "pdf_url": request_data.pdf_url,
        "recipient_email": request_data.recipient_email,
        "parsed_text": "",
        "extracted_metrics": [],
        "confidence_score": 0.0,
        "analysis_insights": "",
        "trend_comparison": {},
        "errors": [],
        "iteration_count": 0,
        "final_summary": "",
        "send_to_human": False,
        "export_path": None
    }
    
    final_state = None
    try:
        async for output in fio_graph.astream(initial_state):
            node_name = list(output.keys())[0]
            final_state = output[node_name]
            yield f"data: {json.dumps({'node': node_name, 'status': 'completed'})}\n\n"
            await asyncio.sleep(0.1)

        if final_state and "extracted_metrics" in final_state:
            metrics_to_insert = []
            for m in final_state["extracted_metrics"]:
                val = m.get("metric_value")
                if val is None: continue
                metrics_to_insert.append({
                    "report_id": report_id,
                    "metric_name": m.get("metric_name", "Unknown"),
                    "metric_value": val,
                    "context_snippet": m.get("context_snippet", ""),
                    "confidence_score": m.get("confidence_score", 0.0),
                    "reasoning_path": m.get("reasoning_path", "")
                })
            if metrics_to_insert:
                await db_service.upsert_extracted_metrics(metrics_to_insert)

    except Exception as e:
        logger.error(f"Workflow failed: {e}")
        await db_service.log_analysis(report_id, "Orchestrator", "ERROR", str(e))
        yield f"data: {json.dumps({'status': 'failed', 'error': 'FIN-500'})}\n\n"

@router.post("/process-report", response_model=ReportResponse, dependencies=[Depends(verify_api_key)])
async def process_report(request: ProcessReportRequest, background_tasks: BackgroundTasks):
    """
    Trigger the audit processing workflow.
    """
    db_service = await get_db_service()
    try:
        report_data = {
            "company_name": request.company_name,
            "report_year": request.report_year,
            "report_type": request.report_type,
            "raw_pdf_url": request.pdf_url,
            "processing_state": {"status": "PENDING"}
        }
        report_id = await db_service.insert_financial_report(report_data)
        
        async def run_async_workflow():
            initial_state = {
                "report_id": report_id,
                "pdf_url": request.pdf_url,
                "recipient_email": request.recipient_email,
                "parsed_text": "",
                "extracted_metrics": [],
                "confidence_score": 0.0,
                "analysis_insights": "",
                "trend_comparison": {},
                "errors": [],
                "iteration_count": 0,
                "final_summary": "",
                "send_to_human": False,
                "export_path": None
            }
            try:
                final_state = await fio_graph.ainvoke(initial_state)
                
                metrics_to_insert = []
                for m in final_state.get("extracted_metrics", []):
                    val = m.get("metric_value")
                    
                    if val is None:
                        logger.warning(f"Skipping metric {m.get('metric_name')} due to null value")
                        continue
                        
                    metrics_to_insert.append({
                        "report_id": report_id,
                        "metric_name": m.get("metric_name", "Unknown"),
                        "metric_value": val,
                        "context_snippet": m.get("context_snippet", ""),
                        "confidence_score": m.get("confidence_score", 0.0),
                        "reasoning_path": m.get("reasoning_path", "")
                    })
                
                if metrics_to_insert:
                    await db_service.upsert_extracted_metrics(metrics_to_insert)
                
                if final_state.get("confidence_score", 0) > 0:
                    await db_service.update_report_status(report_id, "COMPLETED")
                else:
                    await db_service.update_report_status(report_id, "FAILED")
                    await db_service.log_analysis(
                        report_id, 
                        "Auditor", 
                        "WARNING", 
                        "Process completed but no valid data found (Confidence 0)"
                    )

            except Exception as e:
                logger.error(f"Workflow failed: {e}")
                await db_service.update_report_status(report_id, "FAILED") 
                await db_service.log_analysis(report_id, "Orchestrator", "ERROR", str(e))
                yield f"data: {json.dumps({'status': 'failed', 'error': 'FIN-500'})}\n\n"

        # Masukkan fungsi async ke background_tasks
        background_tasks.add_task(run_async_workflow)

        return ReportResponse(
            success=True,
            message="Report processing triggered successfully",
            report_id=report_id
        )
    except Exception as e:
        logger.error(f"API failed: {e}")
        return ReportResponse(success=False, message="Internal Server Error", error_code="FIN-500")

@router.post("/process-report-stream", dependencies=[Depends(verify_api_key)])
async def process_report_stream(request: ProcessReportRequest):
    """
    Stream the graph state updates.
    """
    db_service = await get_db_service()
    report_data = {
        "company_name": request.company_name,
        "report_year": request.report_year,
        "report_type": request.report_type,
        "raw_pdf_url": request.pdf_url,
        "processing_state": {"status": "STREAMING"}
    }
    report_id = await db_service.insert_financial_report(report_data)
    
    return StreamingResponse(stream_workflow(request, report_id, db_service), media_type="text/event-stream")