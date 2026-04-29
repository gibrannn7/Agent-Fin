from langchain_groq import ChatGroq
from langchain_core.output_parsers import JsonOutputParser
from app.agents.state import GraphState
from app.core.config import settings
from app.services.parser import get_parser_service
import yaml
import os
import logging

logger = logging.getLogger(__name__)

with open(os.path.join(os.path.dirname(__file__), "prompts.yaml"), "r") as f:
    PROMPTS = yaml.safe_load(f)

llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=settings.groq_api_key)
json_parser = JsonOutputParser()

async def node_layout_analysis(state: GraphState) -> GraphState:
    """Node 1: Parse PDF Asynchronously."""
    parser_service = await get_parser_service()
    text = await parser_service.parse_pdf(state["pdf_url"])
    state["parsed_text"] = text
    return state

async def node_targeted_rag(state: GraphState) -> GraphState:
    """Node 2: Extract Metrics using Robust JsonOutputParser."""
    prompt = PROMPTS["extract_metrics"]["human"].format(context=state["parsed_text"][:4000])
    response = await llm.ainvoke([
        {"role": "system", "content": PROMPTS["extract_metrics"]["system"]},
        {"role": "user", "content": prompt}
    ])
    
    try:
        metrics = json_parser.invoke(response)
        if not isinstance(metrics, list):
            metrics = [metrics]
    except Exception as e:
        metrics = []
        error_msg = f"Failed to parse LLM JSON output: {str(e)}"
        state["errors"].append(error_msg)
        logger.error(error_msg)
        
    state["extracted_metrics"] = metrics
    return state

async def node_cross_check(state: GraphState) -> GraphState:
    """Node 3: Verify constraints rule-based."""
    avg_confidence = 0.0
    if state["extracted_metrics"]:
        scores = []
        for m in state["extracted_metrics"]:
            # Rule-based validation: Penalize missing critical values
            val = m.get("metric_value")
            score = m.get("confidence_score", 0.0)
            if val is None or str(val).strip() == "":
                score = max(0.0, score - 0.5) 
            m["confidence_score"] = score
            scores.append(score)
            
        avg_confidence = sum(scores) / len(scores) if scores else 0.0
        
    state["confidence_score"] = avg_confidence
    state["iteration_count"] = state.get("iteration_count", 0) + 1
    return state

async def node_reflection(state: GraphState) -> str:
    """Node 4: Conditional Edge."""
    if state["confidence_score"] < 0.85 and state["iteration_count"] < 3:
        return "targeted_rag"
    return "cot_reasoner"

async def node_cot_reasoner(state: GraphState) -> GraphState:
    """Node 5: Chain of Thought Reasoning Asynchronously."""
    for metric in state["extracted_metrics"]:
        prompt = PROMPTS["cot_reasoner"]["human"].format(
            metric=metric.get("metric_name", "Unknown"),
            value=metric.get("metric_value", "Unknown"),
            context=metric.get("context_snippet", "")
        )
        response = await llm.ainvoke([
            {"role": "system", "content": PROMPTS["cot_reasoner"]["system"]},
            {"role": "user", "content": prompt}
        ])
        # Insert CoT reasoning directly into the metric dictionary
        metric["reasoning_path"] = response.content
    return state