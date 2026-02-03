import json
import os
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from typing import Optional
from sqlmodel import Session
from src.database.session import engine
from src.database.crud import add_todo, list_todos, update_todo, delete_todo

load_dotenv()

# Configuration: MCP Server operates on behalf of a specific user ID for now
# In a real desktop app integration, this would likely be handled via dynamic context/auth
MCP_USER_ID = os.getenv("MCP_USER_ID")

# Create an MCP server
mcp = FastMCP("Todo Agent MCP")

def get_session():
    return Session(engine)

def get_user_context() -> Optional[str]:
    # Could perform validation here
    return MCP_USER_ID

@mcp.tool()
def add_task(title: str, description: Optional[str] = None) -> str:
    """Add a new task to the todo list."""
    user_id = get_user_context()
    with get_session() as session:
        todo = add_todo(session, title, description, user_id=user_id)
        return f"Task added: {todo.title} (ID: {todo.id})"

@mcp.tool()
def list_tasks(status: Optional[str] = None) -> str:
    """List all tasks, optionally filtered by status ('completed' or 'pending')."""
    user_id = get_user_context()
    with get_session() as session:
        todos = list_todos(session, status, user_id=user_id)
        if not todos:
            return "No tasks found."

        result = []
        for t in todos:
            status_str = "[x]" if t.is_completed else "[ ]"
            result.append(f"{status_str} {t.title} (ID: {t.id})")
        return "\n".join(result)

@mcp.tool()
def update_task(task_id: str, title: Optional[str] = None, description: Optional[str] = None, is_completed: Optional[bool] = None) -> str:
    """Update a task's details. is_completed should be provided as a boolean (True/False)."""
    user_id = get_user_context()
    with get_session() as session:
        # Pass user_id to ensure ownership check
        todo = update_todo(session, task_id, title, description, is_completed, user_id=user_id)
        if not todo:
            return f"Task with ID {task_id} not found or access denied."
        return f"Task updated: {todo.title}"

@mcp.tool()
def delete_task(task_id: str) -> str:
    """Delete a task permanently."""
    user_id = get_user_context()
    with get_session() as session:
        # Pass user_id to ensure ownership check
        success = delete_todo(session, task_id, user_id=user_id)
        if success:
            return f"Task {task_id} deleted."
        return f"Task with ID {task_id} not found or access denied."

if __name__ == "__main__":
    if not MCP_USER_ID:
        print("Warning: MCP_USER_ID not set. Running in global mode (all tasks visible/editable).")
    mcp.run()
