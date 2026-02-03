# Agentic Todo List Application with MCP and Auth

This project implements an intelligent Todo List manager using a Retrieval-Augmented Generation (RAG) style chat interface, powered by OpenAI's GPT-4o. It features a multi-agentic architecture, MCP tool exposure, and secure JWT-based authentication.

## Features

- **Agentic Chat Interface**: Chat with an AI assistant that can manage your todo list.
- **Secure Authentication**: JWT-based login and registration.
- **Multi-User Isolation**: Tasks and chat history are scoped to individual users.
- **Persistent Storage**: PostgreSQL database (via Neon).
- **Tool Usage**: Autonomous tool execution (`add_todo`, `list_todos`, etc.).
- **MCP Server**: Exposes task management tools via the Model Context Protocol.
- **Frontend**: Responsive ChatKit web interface.

## Tech Stack

- **Backend**: FastAPI + Python
- **Database**: PostgreSQL (Neon) with SQLModel
- **AI**: OpenAI API
- **MCP**: Official MCP SDK
- **Auth**: Python-Jose + Passlib (JWT)
- **Frontend**: HTML/JS/Bootstrap

## Structure

```
/
├── backend/            # FastAPI Backend
│   ├── src/
│   │   ├── agent/      # Agent logic (OpenAI)
│   │   ├── api/        # API Routes (Auth, Chat)
│   │   ├── database/   # DB Connection & CRUD
│   │   ├── models/     # SQLModel entities
│   │   ├── tools/      # Tool registry
│   │   ├── auth.py     # Auth utilities
│   │   └── main.py     # App entry point
│   ├── mcp_server.py   # MCP Server definition
│   └── migrations/     # Alembic migrations
├── frontend/           # ChatKit UI
│   └── index.html
└── specs/              # Design specifications
    ├── agent_rules.md
    └── mcp_spec.md
```

## Setup

1. **Install dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
2. **Environment Configuration**:
   Create a `.env` file in `backend/`:
   ```env
   DATABASE_URL=postgresql://user:password@host/dbname
   OPENAI_API_KEY=sk-...
   ```
3. **Run the Application**:
   ```bash
   # From backend/ directory
   uvicorn src.main:app --reload
   ```
   Visit `http://127.0.0.1:8000/`

## MCP Server
To use the tools via MCP (e.g. in Claude Desktop):
```bash
python backend/mcp_server.py
```
*(Note: Standalone MCP currently runs with direct DB access)*
