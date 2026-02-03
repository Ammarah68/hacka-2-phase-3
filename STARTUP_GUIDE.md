# RAG Chatbot - Startup Guide

## Prerequisites
- Python 3.8+
- Pip package manager

## Setup Instructions

### 1. Navigate to the backend directory:
```bash
cd D:\NewQ-4\ph-2-ragchatbot\backend
```

### 2. Install dependencies (if not already installed):
```bash
pip install -r requirements.txt
```

### 3. Run the server:

#### Option A: Using the batch file (recommended on Windows):
Double-click `start_server.bat` OR run in command prompt:
```bash
start_server.bat
```

#### Option B: Using Python directly:
```bash
python run_server.py
```

#### Option C: Using Uvicorn with a specific port:
```bash
uvicorn src.main:app --host 127.0.0.1 --port 8080
```

## Troubleshooting

### If you get "access forbidden" error:
1. Make sure no other instance of the server is running
2. Try running the command prompt as Administrator
3. Try a different port (e.g., 8080, 5000, 3000)
4. Check Windows Firewall settings

### Server will be available at:
- API Documentation: http://127.0.0.1:[PORT]/docs
- Frontend: http://127.0.0.1:[PORT]

### To stop the server:
Press Ctrl+C in the terminal/command prompt where it's running

## Environment Variables
Make sure your `.env` file in the backend directory contains:
```
DATABASE_URL=sqlite:///./todo_app.db
OPENAI_API_KEY=your_openai_api_key_here
MCP_USER_ID=user123
```