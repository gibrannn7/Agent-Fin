from app.agents.state import GraphState
from app.services.telegram import get_telegram_service
from app.services.brevo import get_brevo_service
from app.services.db import get_db_service
import pandas as pd
import tempfile
import os

async def node_trend_analysis(state: GraphState) -> GraphState:
    """Node 1: Compare with golden dataset (Async Setup)."""
    db_service = await get_db_service()
    
    # Eksekusi logic evaluasi dan tren secara nyata ke DB
    trend_data = await db_service.calculate_trend_and_accuracy(state["report_id"])
    state["trend_comparison"] = trend_data
    
    return state

async def node_summary_generator(state: GraphState) -> GraphState:
    """Node 2: Create Summary using Async LLM invocation."""
    from app.agents.auditor_workflow import llm, PROMPTS
    
    prompt = PROMPTS["summary_generator"]["human"].format(
        extracted_metrics=state["extracted_metrics"],
        trend_comparison=state["trend_comparison"]
    )
    response = await llm.ainvoke([
        {"role": "system", "content": PROMPTS["summary_generator"]["system"]},
        {"role": "user", "content": prompt}
    ])
    state["final_summary"] = response.content
    return state

async def node_data_export(state: GraphState) -> GraphState:
    """Node 4: Export to XLSX and retain file path."""
    if state["extracted_metrics"]:
        df = pd.DataFrame(state["extracted_metrics"])
        # Save securely to a temporary directory without unlinking immediately
        tmp_path = os.path.join(tempfile.gettempdir(), f"export_{state['report_id']}.xlsx")
        df.to_excel(tmp_path, index=False)
        state["export_path"] = tmp_path
    else:
        state["export_path"] = None
    return state

async def node_distribution(state: GraphState) -> GraphState:
    """Node 3: Distribution via Async Services."""
    telegram_service = await get_telegram_service()
    brevo_service = await get_brevo_service()
    db_service = await get_db_service()
    
    export_msg = f"\nExport attached at: {state.get('export_path', 'No export generated')}"
    
    if state["confidence_score"] < 0.85:
        msg = f"Alert: Low confidence ({state['confidence_score']}) for Report ID: {state['report_id']}\nHuman intervention needed.{export_msg}"
        await telegram_service.send_message(msg)
        state["send_to_human"] = True
    else:
        html_content = f"<p>{state.get('final_summary', '')}</p><p>Data exported to secure local storage: {state.get('export_path', 'N/A')}</p>"
        await brevo_service.send_email(
            to_email=state["recipient_email"],
            subject="Financial Intelligence Briefing",
            content=html_content,
            is_verified=True
        )
        state["send_to_human"] = False
        
    await db_service.update_report_status(state["report_id"], "COMPLETED")
    return state