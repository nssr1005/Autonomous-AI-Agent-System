import streamlit as st
from agentflow.workflow import create_plan, execute_workflow
from agentflow.llm import get_llm_status

st.set_page_config(page_title="AgentFlow | Multi-Agent Workspace", page_icon="🤖", layout="wide")
st.title("🤖 AgentFlow")
st.caption("A human-supervised multi-agent workflow for research, analysis, and report generation")

with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input("OpenAI API key", type="password", help="Optional. Without a key, AgentFlow runs in transparent demo mode.")
    model_name = st.selectbox("Model", ["gpt-4o-mini", "gpt-4.1-mini", "gpt-4o"], index=0)
    st.divider()
    st.markdown("**Agent team**")
    st.markdown("- Planner — breaks down the request\n- Researcher — gathers relevant information\n- Analyst — evaluates evidence\n- Writer — creates the deliverable\n- Reviewer — checks quality and gaps")
    st.caption("Human approval is required before execution.")

if "plan" not in st.session_state:
    st.session_state.plan = None
if "approved" not in st.session_state:
    st.session_state.approved = False
if "result" not in st.session_state:
    st.session_state.result = None

task = st.text_area(
    "What should the agent team accomplish?",
    placeholder="Example: Research the pros and cons of retrieval-augmented generation for a small business knowledge assistant. Compare costs, risks, and implementation options.",
    height=120
)

col1, col2 = st.columns([1, 1])
with col1:
    generate = st.button("1 · Create execution plan", type="primary", use_container_width=True)
with col2:
    reset = st.button("Reset workspace", use_container_width=True)

if reset:
    for k in ["plan", "approved", "result"]:
        st.session_state[k] = None if k != "approved" else False
    st.rerun()

if generate:
    if not task.strip():
        st.warning("Enter a task first.")
    else:
        with st.spinner("Planner is preparing a workflow..."):
            st.session_state.plan = create_plan(task.strip(), api_key or None, model_name)
            st.session_state.approved = False
            st.session_state.result = None

if st.session_state.plan:
    st.divider()
    st.subheader("Execution plan")
    st.write(st.session_state.plan["objective"])
    for i, step in enumerate(st.session_state.plan["steps"], 1):
        st.markdown(f"**{i}. {step['agent']}** — {step['action']}")
        st.caption(step.get("deliverable", ""))
    st.warning("Review the plan before allowing agents to execute. External research may send search queries to a third-party search provider.")
    approve_col, reject_col = st.columns(2)
    with approve_col:
        if st.button("Approve plan and run agents", type="primary", use_container_width=True):
            st.session_state.approved = True
    with reject_col:
        if st.button("Reject plan", use_container_width=True):
            st.session_state.plan = None
            st.session_state.approved = False
            st.rerun()

if st.session_state.approved and st.session_state.result is None:
    with st.spinner("Agents are collaborating... this may take a minute."):
        st.session_state.result = execute_workflow(
            task=task.strip(),
            plan=st.session_state.plan,
            api_key=api_key or None,
            model_name=model_name
        )
    st.rerun()

if st.session_state.result:
    result = st.session_state.result
    st.divider()
    st.subheader("Agent outputs")
    for item in result["agent_log"]:
        with st.expander(f"{item['agent']} · {item['status']}", expanded=False):
            st.markdown(item["content"])
    st.subheader("Final deliverable")
    st.markdown(result["final"])
    st.download_button("Download final report", result["final"], "agentflow_report.md", "text/markdown")
    st.caption(f"Execution mode: {result['mode']} · Human approval: granted")
