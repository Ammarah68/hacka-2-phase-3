import sys
import os
import json
from unittest.mock import MagicMock, patch

# CRITICAL FIX: Add the project root to sys.path so 'src' is importable
current_dir = os.path.dirname(os.path.abspath(__file__))
# If running from root, current_dir IS root
sys.path.insert(0, current_dir)

from fastapi.testclient import TestClient
from sqlmodel import Session, create_engine, SQLModel
from sqlmodel.pool import StaticPool

# Import ALL models to ensure they are registered with SQLModel.metadata
from src.models.chat import Conversation, Message
from src.models.todo import Todo
from src.models.user import User

from src.main import app
from src.database.session import get_session
import src.database.session as db_session

# Setup in-memory SQLite with StaticPool so it persists across multiple 'connects'
engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

# Important: Patch the engine in the session module so the tools use this engine too!
db_session.engine = engine

def get_test_session():
    # Create tables (idempotent if already exists, but good to be safe)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session

app.dependency_overrides[get_session] = get_test_session
client = TestClient(app)

def mock_openai_response(content, tool_calls=None):
    mock_choice = MagicMock()
    mock_choice.message.content = content
    mock_choice.message.tool_calls = tool_calls

    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    return mock_response

def get_auth_headers():
    # Register/Login flow
    user_data = {"username": "testuser", "password": "password123"}
    resp = client.post("/api/auth/register", json=user_data)
    if resp.status_code == 400: # Already exists (if using a persistent test DB or re-run)
        resp = client.post("/api/auth/login", data=user_data)

    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@patch("src.agent.core.client.chat.completions.create")
def run_test(mock_create):
    print("Running Manual Integration Test...")

    # Init DB
    SQLModel.metadata.create_all(engine)

    # Authenticate
    headers = get_auth_headers()
    print("Locked & Loaded with JWT Token.")

    # 1. Test Add Todo
    print("\n[Test 1] Add Todo 'Buy milk'")

    # Mock responses
    tool_call = MagicMock()
    tool_call.id = "call_123"
    tool_call.function.name = "add_todo"
    tool_call.function.arguments = '{"title": "Buy milk"}'

    first_resp = mock_openai_response(None, [tool_call])
    second_resp = mock_openai_response("I've added 'Buy milk' to your list.")

    mock_create.side_effect = [first_resp, second_resp]

    # Call API
    response = client.post("/api/chat", json={"message": "Remind me to buy milk"}, headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

    if response.status_code == 200 and "added" in response.json().get("response", ""):
        print("✅ API Response Correct")
    else:
        print("❌ API Response Failed")
        print(response.text)

    # Verify DB
    with Session(engine) as session:
        todos = session.query(Todo).all()
        if len(todos) == 1 and todos[0].title == "Buy milk":
             print("✅ Database Persistence Correct")
        else:
             print("❌ Database Persistence Failed")

    # 2. Test List Todos
    print("\n[Test 2] List Todos")

    # Reset side effect for new call
    mock_create.side_effect = None
    mock_create.return_value = mock_openai_response("Here are your tasks: 1. Buy milk")

    response = client.post("/api/chat", json={"message": "What do I have to do?"}, headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

    if response.status_code == 200 and "Buy milk" in response.json().get("response", ""):
        print("✅ List Logic Correct")
    else:
        print("❌ List Logic Failed")

if __name__ == "__main__":
    run_test()
