from typing import TypedDict, List, Dict, Any

class AgentState(TypedDict):
    assignments: List[Dict[str, Any]]
    previous_assignments: List[Dict[str, Any]]
    new_items: List[Dict[str, Any]]
    decisions: List[Dict[str, Any]]
    actions_taken: List[str]
    reflections: List[Dict[str, Any]]