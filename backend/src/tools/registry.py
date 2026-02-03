import inspect
from typing import Callable, List, Dict, Any, get_type_hints
from ..database.crud import add_todo, list_todos, update_todo, delete_todo
from ..database.session import engine
from sqlmodel import Session

# In a real MCP setup, we'd use the mcp sdk to define these.
# For this Agentic "Stack" approach using OpenAI, we will wrap these functions
# into OpenAI compatible tool definitions and a registry that can execute them.

# We need a way to inject the session into the tools since the agent won't provide it
def run_with_session(func: Callable, user_id: str = None, **kwargs):
    with Session(engine) as session:
        # Add user_id to kwargs if provided
        if user_id is not None:
            kwargs['user_id'] = user_id
        return func(session=session, **kwargs)

# Registry of tools
class ToolRegistry:
    def __init__(self):
        self.tools = {}

    def register(self, func: Callable):
        self.tools[func.__name__] = func
        return func

    def get_openai_tools(self) -> List[Dict[str, Any]]:
        """Convert registered functions to OpenAI tool schema."""
        tools_schema = []
        for name, func in self.tools.items():
            # Basic introspection to generate schema
            # In production this should be more robust or use Pydantic
            sig = inspect.signature(func)
            doc = inspect.getdoc(func) or "No description"

            parameters = {
                "type": "object",
                "properties": {},
                "required": []
            }

            for param_name, param in sig.parameters.items():
                if param_name == "session":
                    continue

                # Exclude user_id from OpenAI schema so LLM doesn't try to guess it
                if param_name == "user_id":
                    continue

                param_type = "string"
                if param.annotation == bool:
                    param_type = "boolean"
                elif param.annotation == int:
                    param_type = "integer"
                elif param.annotation == inspect.Parameter.empty:
                    param_type = "string"  # Default fallback

                parameters["properties"][param_name] = {
                    "type": param_type,
                    "description": f"Parameter {param_name}"
                }

                if param.default == inspect.Parameter.empty and param_name != 'user_id':
                    parameters["required"].append(param_name)

            tool_def = {
                "type": "function",
                "function": {
                    "name": name,
                    "description": doc,
                    "parameters": parameters
                }
            }
            tools_schema.append(tool_def)

        return tools_schema

    def execute(self, tool_name: str, arguments: Dict[str, Any], user_id: str = None):
        if tool_name not in self.tools:
            raise ValueError(f"Tool {tool_name} not found")

        func = self.tools[tool_name]
        return run_with_session(func, user_id=user_id, **arguments)

registry = ToolRegistry()

# Registering tools
registry.register(add_todo)
registry.register(list_todos)
registry.register(update_todo)
registry.register(delete_todo)
