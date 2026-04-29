from langgraph.graph import StateGraph, END
from app.agents.state import GraphState
from app.agents.auditor_workflow import (
    node_layout_analysis,
    node_targeted_rag,
    node_cross_check,
    node_reflection,
    node_cot_reasoner
)
from app.agents.strategist_workflow import (
    node_trend_analysis,
    node_summary_generator,
    node_data_export,
    node_distribution
)

def build_fio_graph():
    workflow = StateGraph(GraphState)
    
    # Auditor Workflow
    workflow.add_node("layout_analysis", node_layout_analysis)
    workflow.add_node("targeted_rag", node_targeted_rag)
    workflow.add_node("cross_check", node_cross_check)
    workflow.add_node("cot_reasoner", node_cot_reasoner)
    
    # Strategist Workflow
    workflow.add_node("trend_analysis", node_trend_analysis)
    workflow.add_node("summary_generator", node_summary_generator)
    workflow.add_node("data_export", node_data_export)
    workflow.add_node("distribution", node_distribution)
    
    # Edges
    workflow.set_entry_point("layout_analysis")
    workflow.add_edge("layout_analysis", "targeted_rag")
    workflow.add_edge("targeted_rag", "cross_check")
    
    # Conditional edge for Reflection
    workflow.add_conditional_edges(
        "cross_check",
        node_reflection,
        {
            "targeted_rag": "targeted_rag",
            "cot_reasoner": "cot_reasoner"
        }
    )
    
    workflow.add_edge("cot_reasoner", "trend_analysis")
    workflow.add_edge("trend_analysis", "summary_generator")
    workflow.add_edge("summary_generator", "data_export")
    workflow.add_edge("data_export", "distribution")
    workflow.add_edge("distribution", END)
    
    return workflow.compile()

fio_graph = build_fio_graph()
