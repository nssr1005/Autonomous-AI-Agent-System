# AgentFlow — Human-Supervised Multi-Agent AI Workflow

AgentFlow is a portfolio application that coordinates five specialized roles—Planner, Researcher, Analyst, Writer, and Reviewer—to turn a user request into a reviewed deliverable. It includes a human approval gate, optional OpenAI-powered agent reasoning, bounded utility tools, and a Streamlit interface.

## Capabilities

- **Multi-agent workflow:** separate role prompts and sequential hand-offs
- **Planning:** creates a proposed execution plan before work begins
- **Human-in-the-loop:** user must approve the plan before execution
- **Research tool:** optional DuckDuckGo web search with returned URLs
- **Calculation tool:** safe arithmetic evaluator that does not execute arbitrary Python
- **Review stage:** checks the draft for gaps, caveats, and unsupported claims
- **Export:** download the final deliverable as Markdown
- **Demo mode:** works without an OpenAI API key using transparent fallback outputs

## Architecture

```text
User task
   |
   v
Planner ----> Proposed plan
   |
   v
Human approval gate
   |
   v
Researcher ----> DuckDuckGo search tool (optional)
   |
   v
Analyst --------> evidence and trade-off analysis
   |
   v
Writer ---------> structured deliverable
   |
   v
Reviewer -------> reviewed final output
```

## Run locally

```bash
git clone https://github.com/YOUR_USERNAME/AgentFlow.git
cd AgentFlow
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`).

## OpenAI-powered mode

1. Create an API key in your OpenAI developer account.
2. Launch the app and enter the key in the sidebar.
3. Select a supported model from the dropdown.
4. Create a plan, review it, and explicitly approve before execution.

The key is held in Streamlit session state/input for the current app session and is not written to a project file. Never commit API keys to GitHub. API usage may incur charges.

## Demo mode

Leave the API key blank. The app will use deterministic fallback content and can still demonstrate the workflow UI and approval gate. Live search may work if the optional DuckDuckGo package is installed and network access is available; no search result is fabricated when it fails.

## Project structure

```text
AgentFlow/
├── app.py
├── agentflow/
│   ├── __init__.py
│   ├── llm.py
│   ├── tools.py
│   └── workflow.py
├── examples/
│   └── sample_tasks.md
├── tests/
│   └── test_tools.py
├── requirements.txt
├── .env.example
└── README.md
```

## Tests

```bash
pytest -q
```

## Design and safety notes

- The approval gate is a user-interface checkpoint before agent execution; it is not a security boundary for untrusted production workflows.
- Search queries are sent to DuckDuckGo when live search is enabled. Do not submit confidential information in search prompts.
- Model output can be incorrect. Review source quality and verify consequential claims.
- This starter does not provide authentication, multi-user isolation, persistent audit storage, robust retries, token/cost budgets, or production-grade observability.
- Treat generated content as a draft. Human review is required before external use.

## Suggested resume description

**AgentFlow — Human-Supervised Multi-Agent AI Workflow**
- Developed a multi-agent workflow coordinating planner, researcher, analyst, writer, and reviewer roles to produce structured task deliverables.
- Implemented a human approval checkpoint, optional LLM-backed agent execution, bounded arithmetic utility, and web-research integration.
- Built a Streamlit interface with execution logs and Markdown report export.

Only claim OpenAI-powered execution or live web research if you have run those modes successfully.
