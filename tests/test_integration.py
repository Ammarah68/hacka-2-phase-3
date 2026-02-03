import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from src.main import app
from src.database.session import get_session
from sqlmodel import Session, create_engine, SQLModel
from src.models.todo import Todo

# Setup in-memory SQLite for testing
engine = create_engine("sqlite:///:memory:")

def get_test_session():
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)

app.dependency_overrides[get_session] = get_test_session
client = TestClient(app)

# Mock OpenAI client response
def mock_openai_response(content, tool_calls=None):
    mock_choice = MagicMock()
    mock_choice.message.content = content
    mock_choice.message.tool_calls = tool_calls

    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    return mock_response

@patch("src.agent.core.client.chat.completions.create")
def test_add_todo_flow(mock_create):
    # Setup mock for tool call (first LLM response)
    tool_call = MagicMock()
    tool_call.id = "call_123"
    tool_call.function.name = "add_todo"
    tool_call.function.arguments = '{"title": "Buy milk"}'

    # First call returns tool call
    first_resp = mock_openai_response(None, [tool_call])

    # Second call returns final confirmation
    second_resp = mock_openai_response("I've added 'Buy milk' to your list.")

    mock_create.side_effect = [first_resp, second_resp]

    # Test API
    response = client.post("/api/chat", json={"message": "Remind me to buy milk"})

    assert response.status_code == 200
    data = response.json()
    assert data["response"] == "I've added 'Buy milk' to your list."
    assert "conversation_id" in data

    # Verify DB state
    with Session(engine) as session:
        todos = session.query(Todo).all()
        assert len(todos) == 1
        assert todos[0].title == "Buy milk"

@patch("src.agent.core.client.chat.completions.create")
def test_list_todos_flow(mock_create):
    # Pre-populate DB
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Todo(title="Existing Task"))
        session.commit()

    # Mock response
    mock_create.return_value = mock_openai_response("Here are your tasks: 1. Existing Task")

    response = client.post("/api/chat", json={"message": "What do I have to do?"})

    assert response.status_code == 200
    assert "Existing Task" in response.json()["response"]
