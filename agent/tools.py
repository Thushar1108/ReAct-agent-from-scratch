class ToolNotFound(Exception): pass
class BadArgs(Exception): pass
class BadExpression(Exception): pass

import ast
ALLOWED = {
    ast.Expression,
    ast.Constant,
    ast.BinOp,
    ast.UnaryOp,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.Pow,
    ast.Mod,
    ast.USub,
    ast.UAdd,
    ast.Compare,
    ast.Eq,
    ast.NotEq,
    ast.Lt,
    ast.LtE,
    ast.Gt,
    ast.GtE,
    ast.BoolOp,
    ast.And,
    ast.Or,
    ast.Not,
    ast.IfExp,
}

def calculator(expression):
    """
    Evaluate a mathematical expression safely.
    """
    try:
        # Parse the expression into an AST
        tree = ast.parse(expression, mode='eval')

        # Check that all nodes are allowed
        for node in ast.walk(tree):
            if type(node) not in ALLOWED:
                raise BadExpression(
                        f"Disallowed expression: {expression}. Only numbers and + - * / ** % ( ) are allowed. "
                        f"Use ** for powers, not ^. Do not repeat the same call; if no calculation is needed, give a final_answer."
                    )    

        # Evaluate the expression
        return eval(compile(tree, filename="<ast>", mode="eval"))
    except BadExpression:
        raise
    except Exception as e:
        raise BadExpression(f"Error evaluating expression '{expression}': {e}")


TOOLS = {
    "calculator": {
        "description": "Evaluate an arithmetic expression.",
        "args": {"expression": "string, e.g. '17*23'"},
        "fn": calculator,
    }
}


def run_tool(tool_name, args):
    if tool_name not in TOOLS:
        raise ToolNotFound(f"Tool {tool_name} not found.")
    elif args.keys() != TOOLS[tool_name]["args"].keys():
        raise BadArgs(f"Arguments for tool {tool_name} do not match. Expected {TOOLS[tool_name]['args'].keys()}, got {args.keys()}.")
    elif not isinstance(args, dict):
        raise BadArgs(f"args must be a dict, got {type(args).__name__}")
    tool = TOOLS[tool_name]
    return tool["fn"](**args)