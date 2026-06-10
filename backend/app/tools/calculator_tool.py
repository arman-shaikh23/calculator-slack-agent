import math
from typing import Dict, Any, Optional

def calculate(expression: str) -> Dict[str, Any]:
    """
    Evaluates a mathematical expression safely.
    Supports basic arithmetic (+, -, *, /), percentage, power (^ or **), and sqrt().
    Examples: 
        25 + 15
        100 / 4
        12 * 18
        sqrt(144)
        20% of 500
    """
    try:
        # Preprocessing the expression
        expr = expression.lower().strip()
        
        # Handle percentage (e.g. "20% of 500")
        if "% of" in expr:
            parts = expr.split("% of")
            if len(parts) == 2:
                percent = float(parts[0].strip())
                value = float(parts[1].strip())
                return {"result": (percent / 100) * value}
        
        # Replace sqrt(x) with math.sqrt(x) pattern and ^ with ** for eval
        expr = expr.replace('^', '**')
        if 'sqrt' in expr:
            import re
            # Replace sqrt(144) with math.sqrt(144)
            expr = re.sub(r'sqrt\(([^)]+)\)', r'math.sqrt(\1)', expr)
        
        # Handle simple % as modulo just in case, though usually people mean percentage
        # Since eval is dangerous, we restrict the globals and locals
        allowed_names = {"math": math}
        
        # Compile and evaluate
        code = compile(expr, "<string>", "eval")
        
        # Ensure no other builtins are available
        for name in code.co_names:
            if name not in allowed_names and name not in ['math', 'sqrt']:
                raise NameError(f"Use of {name} is not allowed")
                
        result = eval(code, {"__builtins__": {}}, allowed_names)
        
        return {"result": result}
    except Exception as e:
        return {"error": f"Failed to evaluate expression: {str(e)}"}

class CalculatorTool:
    name = "calculator"
    description = "Useful for mathematical calculations. Provide an expression like '25 + 15', '100 / 4', 'sqrt(144)', '20% of 500'."
    
    @staticmethod
    def execute(expression: str) -> Dict[str, Any]:
        return calculate(expression)
