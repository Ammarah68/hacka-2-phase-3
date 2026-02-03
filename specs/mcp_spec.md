# MCP Server Specification

## Overview
The MCP server exposes the Todo List tools to external clients via the Model Context Protocol.

## Tools
- `add_task(title: str, description: Optional[str] = None) -> str`
- `list_tasks(status: Optional[str] = None) -> str`
- `update_task(task_id: str, title: Optional[str] = None, description: Optional[str] = None, is_completed: Optional[bool] = None) -> str`
- `delete_task(task_id: str) -> str`

*Note: The `mcp_server.py` uses the `MCP_USER_ID` environment variable to scope operations to a specific user. If not set, it operates globally (potentially unsafe in multi-user production environments).*

## Configuration
- `MCP_USER_ID`: (Optional) The UUID of the user to impersonate for task operations.

## Transport
- Stdio (Standard Input/Output)
