"""Small, bounded tools used by the agents. Search is optional and returns source URLs."""
import ast
import operator
from typing import Any

_ALLOWED = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg,
    ast.Mod: operator.mod, ast.FloorDiv: operator.floordiv
}

def safe_calculate(expression: str) -> float:
    """Evaluate basic arithmetic only; no names, calls, attributes, or arbitrary Python."""
    tree = ast.parse(expression, mode="eval")
    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED:
            left, right = walk(node.left), walk(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("Exponent too large")
            return _ALLOWED[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED:
            return _ALLOWED[type(node.op)](walk(node.operand))
        raise ValueError("Only basic arithmetic expressions are allowed")
    result = walk(tree)
    if abs(result) > 1e15:
        raise ValueError("Result exceeds safety limit")
    return result

def web_search(query: str, max_results: int = 5) -> list[dict[str, str]]:
    """Search the public web with DuckDuckGo. Returns empty list if unavailable."""
    try:
        from ddgs import DDGS
        results = DDGS().text(query, max_results=max_results)
        return [
            {"title": str(r.get("title", "")), "url": str(r.get("href", "")),
             "snippet": str(r.get("body", ""))}
            for r in results
        ]
    except Exception:
        return []
