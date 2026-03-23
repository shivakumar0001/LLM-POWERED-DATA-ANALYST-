import pandas as pd
import numpy as np


def execute_code(code, df):
    """Execute generated Pandas code safely."""
    try:
        local_vars = {
            "df": df.copy(),
            "pd": pd,
            "np": np,
        }
        exec(code, {"__builtins__": __builtins__}, local_vars)
        result = local_vars.get("result")
        if result is None:
            return "No result returned. Make sure code assigns to 'result' variable."
        return result
    except Exception as e:
        return f"Error executing code: {str(e)}"


def validate_code(code):
    """Basic validation of generated code."""
    # Only block truly dangerous calls, not 'import'
    dangerous = ["open(", "exec(", "eval(", "subprocess", "os.system", "__import__"]
    for kw in dangerous:
        if kw in code:
            return False, f"Code contains potentially dangerous keyword: {kw}"
    return True, "Code is safe"
