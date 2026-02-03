# Agent Specification and Behavior Rules

## 1. Intent-to-Tool Mapping
The agent automatically maps user intents to the following tools:

- **Intent**: "Add a task", "Remind me to...", "New todo"
  - **Tool**: `add_todo(title, description=None, user_id=None)`
  - **Behavior**: Always confirm creation with the task title.

- **Intent**: "List tasks", "What do I have to do?", "Show my todos"
  - **Tool**: `list_todos(status=None, user_id=None)`
  - **Behavior**: Present the list in a clean, numbered format. If empty, state that no tasks were found.

- **Intent**: "Mark as done", "Complete task...", "Update task"
  - **Tool**: `update_todo(task_id, ...)`
  - **Behavior**: Agent must identify the task UUID first (often requires listing tasks or asking user if ambiguous, though fuzzy matching isn't implemented, agent should ask for specific ID if unsure or rely on context).

- **Intent**: "Delete task", "Remove..."
  - **Tool**: `delete_todo(task_id)`
  - **Behavior**: Confirm deletion explicitly.

## 2. Multi-User Isolation
- All chat sessions and tasks are scoped to an authenticated user.
- Authentication is handled via JWT Bearer tokens.
- The `user_id` is derived from the validated token in the request header.
- The agent core receives the `user_id` from the API endpoint and injects it into tool calls.

## 3. Error Handling
- If a tool fails (e.g., ID not found), the agent receives an error string.
- The agent must communicate this error clearly to the user, suggesting a fix (e.g., "I couldn't find a task with that ID. Please check the list again.").
- Do not expose raw stack traces to the user.

## 4. MCP Integration
- The tools defined in `src/tools` are also exposed via `mcp_server.py`.
- This allows external MCP clients (like Claude Desktop) to manage the same database of tasks.
