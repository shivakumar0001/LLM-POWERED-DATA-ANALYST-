from .pandas_agent import generate_pandas_code
from .code_executor import execute_code, validate_code

def analyze_data(question, df):
    """Data analysis agent - generates and executes Pandas code"""
    # Generate code
    code = generate_pandas_code(question, df)
    
    # Validate code
    is_safe, message = validate_code(code)
    if not is_safe:
        return None, code, message
    
    # Execute code
    result = execute_code(code, df)
    
    return result, code, "Success"
