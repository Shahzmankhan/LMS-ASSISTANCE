# agent/orchestrator.py

from langgraph.graph import StateGraph

from agent.state import AgentState

from agent.nodes import (
    perception_node,
    memory_node,
    planning_node,
    action_node,
    reflection_node
)


# =========================
# BUILD AGENT GRAPH
# =========================
def build_agent():
    """
    Creates the LangGraph-based agentic workflow:
    perception → memory → planning → action → reflection
    """

    print("[Orchestrator] Building agent graph...")

    # initialize graph with state schema
    graph = StateGraph(AgentState)

    # -------------------------
    # Register nodes
    # -------------------------
    graph.add_node("perception", perception_node)
    graph.add_node("memory", memory_node)
    graph.add_node("planning", planning_node)
    graph.add_node("action", action_node)
    graph.add_node("reflection", reflection_node)

    # -------------------------
    # Define flow (edges)
    # -------------------------
    graph.set_entry_point("perception")

    graph.add_edge("perception", "memory")
    graph.add_edge("memory", "planning")
    graph.add_edge("planning", "action")
    graph.add_edge("action", "reflection")

    # End after reflection (single agent cycle)
    graph.set_finish_point("reflection")

    print("[Orchestrator] Agent graph built successfully.")

    # compile graph into executable agent
    return graph.compile()