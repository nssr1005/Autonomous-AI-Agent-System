from typing import Optional

def get_llm(api_key: Optional[str], model_name: str = "gpt-4o-mini"):
    if not api_key:
        return None
    try:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=model_name, api_key=api_key, temperature=0.2)
    except Exception as exc:
        raise RuntimeError("Could not initialize the OpenAI model. Check the API key and dependencies.") from exc

def invoke(llm, system_prompt: str, user_prompt: str, fallback: str) -> str:
    if llm is None:
        return fallback
    from langchain_core.messages import SystemMessage, HumanMessage
    response = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)])
    return response.content if isinstance(response.content, str) else str(response.content)
