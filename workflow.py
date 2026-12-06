from typing import Optional
from agentflow.llm import get_llm, invoke
from agentflow.tools import web_search

AGENTS = {
    "Planner": "Decompose a user request into a short, ordered plan with concrete deliverables.",
    "Researcher": "Find useful factual context, distinguish evidence from assumptions, and retain source URLs.",
    "Analyst": "Compare evidence, identify trade-offs, risks, uncertainties, and practical implications.",
    "Writer": "Produce a clear, useful deliverable that directly answers the task.",
    "Reviewer": "Review for unsupported claims, missing caveats, contradictions, and clarity."
}

def create_plan(task: str, api_key: Optional[str] = None, model_name: str = "gpt-4o-mini"):
    llm = get_llm(api_key, model_name)
    fallback = (
        "1. Clarify the objective and success criteria.\n"
        "2. Gather relevant information and identify source quality.\n"
        "3. Analyze findings, options, risks, and trade-offs.\n"
        "4. Draft a structured response.\n"
        "5. Review the response for gaps and unsupported claims."
    )
    plan_text = invoke(
        llm,
        "You are a workflow planner. Return a concise numbered plan. Do not execute it.",
        f"User task:\n{task}\n\nCreate 4–6 steps.",
        fallback
    )
    steps = [
        {"agent": "Researcher", "action": "Gather relevant context and supporting sources", "deliverable": "Evidence notes and source list"},
        {"agent": "Analyst", "action": "Evaluate evidence, options, risks, and trade-offs", "deliverable": "Analysis and recommendations"},
        {"agent": "Writer", "action": "Create the requested deliverable", "deliverable": "Structured draft"},
        {"agent": "Reviewer", "action": "Check factual support, clarity, and limitations", "deliverable": "Reviewed final output"}
    ]
    return {"objective": task, "plan_text": plan_text, "steps": steps}

def execute_workflow(task: str, plan: dict, api_key: Optional[str] = None, model_name: str = "gpt-4o-mini"):
    llm = get_llm(api_key, model_name)
    mode = "OpenAI-powered" if llm else "local demo"
    log = []

    # Researcher: use a query derived from the task; search tool is optional.
    search_results = web_search(task, max_results=5)
    if search_results:
        research_context = "\n\n".join(
            f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['snippet']}" for r in search_results
        )
    else:
        research_context = (
            "No live search results were retrieved. Continue with general knowledge only, "
            "label assumptions, and do not invent citations."
        )
    research_fallback = (
        f"Research brief for: {task}\n\n"
        f"{research_context}\n\n"
        "Research limitations: Sources were not independently verified in this demo. "
        "Where no search results appear, treat statements as background knowledge rather than sourced facts."
    )
    research = invoke(
        llm,
        "You are the Researcher agent. Summarize relevant evidence. Preserve URLs exactly. "
        "Separate sourced observations from assumptions. Never fabricate sources.",
        f"Task: {task}\nSearch material:\n{research_context}",
        research_fallback
    )
    log.append({"agent": "Researcher", "status": "Completed" if search_results else "Completed with limited sources", "content": research})

    analysis_fallback = (
        "## Analysis\n"
        "- The available research material is limited; conclusions should be treated as preliminary.\n"
        "- Validate important claims against primary sources before acting.\n"
        "- Compare options using feasibility, cost, risk, expected benefit, and implementation effort.\n"
        "- Record unresolved assumptions and data gaps rather than treating them as facts."
    )
    analysis = invoke(
        llm,
        "You are the Analyst agent. Analyze only the supplied task and research notes. "
        "Identify trade-offs, risks, uncertainties, and actionable implications.",
        f"Task: {task}\nResearch notes:\n{research}",
        analysis_fallback
    )
    log.append({"agent": "Analyst", "status": "Completed", "content": analysis})

    writer_fallback = (
        f"# Deliverable\n\n## Objective\n{task}\n\n{analysis}\n\n"
        "## Research notes\n" + research
    )
    draft = invoke(
        llm,
        "You are the Writer agent. Produce a well-structured, direct answer to the user's task. "
        "Do not add unsupported facts. Include caveats and source URLs when available.",
        f"Task: {task}\nResearch:\n{research}\nAnalysis:\n{analysis}",
        writer_fallback
    )
    log.append({"agent": "Writer", "status": "Completed", "content": draft})

    review_fallback = (
        "## Review notes\n"
        "- Verify key facts against primary sources before relying on this report.\n"
        "- Distinguish estimates, assumptions, and established facts.\n"
        "- Confirm that recommendations fit the user's constraints."
    )
    reviewed = invoke(
        llm,
        "You are the Reviewer agent. Improve the draft, remove unsupported claims, "
        "flag uncertainties, and return the complete final deliverable. Do not claim verification "
        "that did not occur.",
        f"Task: {task}\nDraft:\n{draft}\nResearch notes:\n{research}",
        draft + "\n\n" + review_fallback
    )
    log.append({"agent": "Reviewer", "status": "Completed", "content": reviewed})

    return {"mode": mode, "agent_log": log, "final": reviewed}
