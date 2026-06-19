# Project Proposal: Agentic LMS Academic Assistant

## 1. Project Title
Agentic LMS Academic Assistant: An Autonomous Student Support Agent for LMS Monitoring, Prioritization, and Academic Task Awareness

## 2. Background and Problem Statement
Students regularly miss important LMS updates because course information is fragmented across assignment pages, course resources, downloadable files, and deadline notices. A conventional script can scrape data and send reminders, but it does not behave like an agent. It does not reason about urgency, reflect on uncertainty, adapt its behavior, or decide which actions matter most.

This project extends the existing LMS automation system into an Agentic AI application. The goal is to build an academic assistant that can observe the LMS environment, maintain a working memory of course activity, decide which tasks require attention, and take bounded actions such as generating alerts, downloading files, and summarizing academic priorities.

## 3. Existing System Baseline
The current codebase already implements a useful automation pipeline:

- Logs into the KIET LMS using an authenticated session.
- Scrapes assignments, due dates, submission status, and instructions.
- Scans course pages for PDF and PowerPoint resources.
- Downloads course files into course-specific folders.
- Stores extracted information in JSON files.
- Sends email reminders for due or overdue assignments.

This baseline demonstrates tool use, environment interaction, and action execution. However, it is still rule-based automation rather than a full agentic system.

## 4. Proposed Agentic AI Extension
The proposed system will transform the current LMS script into an agentic academic assistant with four core capabilities:

1. Perception
The agent continuously gathers information from the LMS, including new assignments, file uploads, deadline changes, and submission status.

2. Memory
The agent stores structured records of assignments, files, previous runs, and alert history so it can compare past and current LMS states.

3. Reasoning and Planning
The agent evaluates urgency, identifies what changed, prioritizes tasks, and decides what action should be taken next instead of following a fixed sequence only.

4. Action
The agent executes useful actions such as downloading newly posted materials, sending intelligent reminders, and generating summarized academic briefings.

## 5. Alignment with Agentic AI Course Concepts
This project aligns well with key Agentic AI topics covered in the course:

- Agentic loop
  The system follows an observe-think-act cycle: collect LMS data, reason over it, then perform actions.

- ReAct pattern
  The agent can be extended to use a reasoning and acting loop where it decides whether to scrape more pages, send a reminder, download resources, or stop.

- Reflection pattern
  After each run, the agent can evaluate whether its previous actions were useful, for example whether a reminder was necessary or whether duplicate downloads were avoided.

- Tool use
  The agent uses external tools such as HTTP requests, file storage, JSON state, and SMTP email.

- Goal-driven behavior
  Instead of merely scraping all pages, the agent can prioritize high-value goals such as identifying urgent, unsubmitted assignments.

- Multi-agent pattern
  The project can be extended into specialized agents such as a scraper agent, planner agent, reminder agent, and summarizer agent coordinated by an orchestrator.

## 6. Proposed Objectives
The main objectives of the project are:

- Build an LMS-connected agent that autonomously monitors academic tasks.
- Detect newly posted assignments and study materials.
- Prioritize assignments based on due date, submission status, and course importance.
- Generate concise summaries of what the student should do next.
- Send context-aware notifications instead of generic reminders.
- Demonstrate agentic design patterns in a practical educational use case.

## 7. Methodology and System Design
The proposed system will be organized into the following modules:

### 7.1 Perception Module
- Login to LMS and maintain an authenticated session.
- Crawl dashboard and course pages.
- Extract assignment metadata, resource links, deadlines, and instructions.

### 7.2 Memory Module
- Persist assignments, course files, and previous run snapshots.
- Track changes between runs, such as new assignments or updated deadlines.
- Store reminder history to avoid repeated alerts.

### 7.3 Planning Module
- Score tasks based on urgency and academic relevance.
- Identify which tasks are unsubmitted and due soon.
- Decide whether to notify, download, summarize, or defer action.

### 7.4 Action Module
- Download newly available learning materials.
- Send reminders for due and overdue assignments.
- Produce a daily or weekly academic summary.

### 7.5 Reflection Module
- Review agent outputs after each cycle.
- Detect false reminders, duplicate downloads, and parsing failures.
- Improve future decisions using logged outcomes.

### 7.6 Technical Stack and Implementation Details
- Programming language: Python 3.11+ will be used as the primary development language.
- Core baseline libraries: `requests` for authenticated HTTP sessions, `BeautifulSoup4` for HTML parsing, `json` for lightweight state persistence, and `smtplib` for email notifications.
- Agent orchestration framework: LangGraph is proposed to implement the agentic workflow as a stateful graph with nodes for perception, memory, planning, action, and reflection. This is more suitable than a simple script because it preserves state transitions and supports iterative observe-think-act cycles.
- Model layer: a lightweight reasoning-capable LLM such as GPT-4o mini will be used for summarization, prioritization justification, and reflective analysis. The LLM will not directly execute external actions; instead, it will generate structured decisions that are validated by Python tool functions.
- Optional local model alternative: if API-based access is not preferred, an open-weight model such as Llama 3.1 8B Instruct can be evaluated for offline summarization and decision support.
- Memory and storage: the prototype will continue with JSON files for assignments, course files, and alert history, while an SQLite database can be added for longer-term memory, faster querying, and run-to-run comparison.
- Tool layer: the existing modules for login, scraping, downloading, and notification will be wrapped as callable tools so that the planning component can invoke them selectively instead of always following a fixed sequence.
- Decision control: the planner will return structured output such as priority score, recommended action, confidence, and rationale. This keeps the system auditable and reduces unsafe or irrelevant actions.
- Deployment approach: the agent can be executed on a scheduled basis using Windows Task Scheduler or a cron-style scheduler so that LMS monitoring occurs automatically each day.
- Security practice: LMS credentials, email passwords, and any model API keys should be stored through environment variables or a `.env` file rather than hard-coded in source files.

## 8. Proposed Agentic Workflow
The target workflow for the final system is:

1. Observe the LMS dashboard and course pages.
2. Extract current assignments and resources.
3. Compare the new state with stored memory.
4. Identify changes, urgency, and unresolved tasks.
5. Decide the best next actions.
6. Execute actions such as notification, download, or summary generation.
7. Reflect on results and update memory.

This workflow directly represents an agentic loop and makes the project suitable for an Agentic AI course rather than only a web scraping assignment.

## 9. Novelty and Academic Value
The value of this project is that it bridges simple automation and true agentic behavior in a real student problem domain. The LMS is an environment with dynamic inputs, incomplete information, and changing deadlines. This makes it a good setting for demonstrating:

- autonomous perception,
- stateful reasoning,
- decision-making under uncertainty,
- tool-augmented action execution,
- and possible multi-agent orchestration.

It also has practical value because it can reduce missed deadlines and improve academic organization.

## 10. Expected Deliverables
The project deliverables will include:

- A working LMS academic assistant implemented in Python.
- A structured memory layer using JSON or a lightweight database.
- Automatic file download and assignment tracking.
- Intelligent reminder and summary generation.
- A demonstration of at least one agentic design pattern such as ReAct or Reflection.
- A final report explaining architecture, workflow, and results.

## 11. Evaluation Criteria
The project can be evaluated using the following criteria:

- Accuracy of assignment and file extraction.
- Correct identification of urgent unsubmitted assignments.
- Reduction of duplicate or unnecessary reminders.
- Robustness against LMS page variation.
- Clarity of generated summaries and notifications.
- Evidence of agentic reasoning rather than fixed automation only.

## 12. Future Enhancements
If extended further, the system can include:

- Natural language summaries using an LLM.
- Conversational querying such as asking, "What should I work on today?"
- Multi-agent coordination with an orchestrator and specialist agents.
- Calendar integration for automatic schedule generation.
- Personalized prioritization based on past student behavior.

## 13. Conclusion
This project proposes an Agentic LMS Academic Assistant that evolves a working LMS scraper into a more intelligent autonomous system. The current implementation already provides the foundation for perception, tool use, and action execution. By adding memory, planning, prioritization, and reflection, the project becomes strongly aligned with Agentic AI concepts and offers a practical, course-relevant demonstration of agentic system design in education.
