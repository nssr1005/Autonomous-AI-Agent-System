import pytest
from agentflow.tools import safe_calculate

def test_safe_calculator():
    assert safe_calculate("(12 + 8) * 2") == 40

def test_rejects_python_execution():
    with pytest.raises(ValueError):
        safe_calculate("__import__('os').system('echo unsafe')")

def test_rejects_names():
    with pytest.raises(ValueError):
        safe_calculate("x + 2")
