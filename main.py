from agent.orchestrator import build_agent

def run_agent():

    print("Starting Agentic LMS System")

    agent = build_agent()

    initial_state = {
        "assignments": [],
        "previous_assignments": [],
        "new_items": [],
        "decisions": [],
        "actions_taken": [],
        "reflections": []
    }

    result = agent.invoke(initial_state)

    print("\n==============================")
    print("AGENT EXECUTION COMPLETED")
    print("==============================\n")

    print("Reflections:")
    for r in result["reflections"]:
        print(r)

if __name__ == "__main__":
    run_agent()