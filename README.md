# RAG Chatbot - Todo Management System

A comprehensive RAG (Retrieval Augmented Generation) chatbot system with todo management capabilities.

## Features

- **AI-Powered Chat Interface**: Interact with an intelligent assistant to manage your todos
- **Secure Authentication**: User registration and login system
- **Full Todo Management**: Create, read, update, and delete todo items
- **Conversation History**: Persistent chat sessions with context
- **Modern Frontend**: Clean, responsive web interface

## Prerequisites

- Python 3.8+
- OpenAI API Key (with sufficient quota)

## Setup Instructions

### 1. Clone and Navigate to Project
```bash
cd ph-2-ragchatbot/backend
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
Update the `.env` file in the backend directory:
```env
DATABASE_URL=sqlite:///./todo_app.db
OPENAI_API_KEY=your_actual_openai_api_key_here
MCP_USER_ID=user123
```

### 4. Start the Server
```bash
python run_server.py
```

Or run directly:
```bash
uvicorn src.main:app --host 127.0.0.1 --port 8000
```

### 5. Access the Application
- **Frontend**: http://127.0.0.1:8000
- **API Docs**: http://127.0.0.1:8000/docs

## Troubleshooting

### Common Issues:

1. **Port Already in Use**: Try a different port by modifying the run_server.py file
2. **Permission Errors**: Run as administrator or check firewall settings
3. **API Key Issues**: Ensure your OpenAI API key is valid and has sufficient quota
4. **Database Issues**: The system uses SQLite by default, which requires no additional setup

### API Key Problems:
If you encounter API quota or authentication errors:
- Verify your OpenAI API key format (should start with `sk-`)
- Check your OpenAI dashboard for billing/quota status
- The system is properly configured if you see API-related error messages

## Architecture

- **Backend**: FastAPI application with authentication and chat endpoints
- **Database**: SQLModel with SQLite (easily swappable for PostgreSQL)
- **AI Integration**: OpenAI GPT models with function calling
- **Frontend**: Single-page application with Bootstrap styling
- **Tools**: Integrated todo management functions

## Development

The system includes:
- Comprehensive error handling
- User session management
- Conversation persistence
- Secure authentication
- Modular code structure

## Notes

- The system is configured to use SQLite by default for easy setup
- All user data is associated with user IDs for multi-user support
- The AI assistant can perform todo operations using function calling
- Frontend automatically connects to backend API endpoints