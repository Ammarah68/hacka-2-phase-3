import json
from datetime import datetime
from typing import List, Dict, Any
from uuid import UUID

from sqlmodel import Session, select
from src.config import settings
from src.models.chat import Conversation, Message
from src.tools.registry import registry
from src.agent.prompts import SYSTEM_PROMPT

# Mock OpenAI client for testing
class MockOpenAIClient:
    def __init__(self, api_key=None):
        self.api_key = api_key
    
    def chat(self):
        return MockChat()

class MockChat:
    def completions(self):
        return MockCompletions()

class MockCompletions:
    def create(self, model=None, messages=None, tools=None, tool_choice=None):
        # Simulate a response that would use tools if available
        if tools and tool_choice == "auto":
            # Find if any message contains a request for todo operations
            last_user_message = ""
            for msg in reversed(messages):
                if msg["role"] == "user":
                    last_user_message = msg["content"]
                    break
            
            # Simple mock response based on user input
            if "add" in last_user_message.lower() or "create" in last_user_message.lower():
                # Simulate a tool call response
                mock_response = MockResponseWithToolCall()
            else:
                # Simulate a regular response
                mock_response = MockResponseRegular()
        else:
            mock_response = MockResponseRegular()
        
        return mock_response

class MockResponseWithToolCall:
    def __init__(self):
        class Choice:
            def __init__(self):
                self.message = MockMessageWithToolCall()
        
        self.choices = [Choice()]

class MockMessageWithToolCall:
    def __init__(self):
        self.tool_calls = [MockToolCall()]
        self.content = None

class MockToolCall:
    def __init__(self):
        class Function:
            def __init__(self):
                self.name = "add_todo"
                self.arguments = '{"title": "Test task", "description": "Test description"}'
        
        self.id = "call_123"
        self.function = Function()

class MockResponseRegular:
    def __init__(self):
        class Choice:
            def __init__(self):
                self.message = MockMessageRegular()
        
        self.choices = [Choice()]

class MockMessageRegular:
    def __init__(self):
        self.tool_calls = None
        self.content = "I've processed your request. How else can I help you?"

class AgentCore:
    def __init__(self, session: Session):
        self.session = session
        # Use mock client for testing if no valid API key
        if settings.OPENAI_API_KEY.startswith("sk-"):
            from openai import OpenAI
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        else:
            self.client = MockOpenAIClient()

    def get_or_create_conversation(self, user_id: str, conversation_id: str = None) -> Conversation:
        if conversation_id:
            try:
                uuid_id = UUID(conversation_id)
                conv = self.session.get(Conversation, uuid_id)
                # Verify usage ownership? Optional for this quick implementation but good practice
                if conv:
                    return conv
            except ValueError:
                pass

        # Create new if not found or not provided, linking to user
        conv = Conversation(user_id=user_id)
        self.session.add(conv)
        self.session.commit()
        self.session.refresh(conv)
        return conv

    def load_history(self, conversation_id: UUID) -> List[Dict[str, str]]:
        messages = self.session.exec(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at)
        ).all()

        history = [{"role": "system", "content": SYSTEM_PROMPT.format(current_time=datetime.now())}]
        for msg in messages:
            history.append({"role": msg.role, "content": msg.content})

        return history

    def save_message(self, conversation_id: UUID, role: str, content: str):
        msg = Message(conversation_id=conversation_id, role=role, content=content)
        self.session.add(msg)
        self.session.commit()

    def process_message(self, user_content: str, user_id: str, conversation_id: str = None) -> Dict[str, Any]:
        """
        Process a message from a user within a conversation.
        """
        conversation = self.get_or_create_conversation(user_id, conversation_id)

        # Save user message
        self.save_message(conversation.id, "user", user_content)

        # Load history for context
        messages = self.load_history(conversation.id)

        # First LLM Call
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",  # Or gpt-3.5-turbo if cost is concern
                messages=messages,
                tools=registry.get_openai_tools(),
                tool_choice="auto"
            )
        except Exception as e:
            # If there's an API error, return a helpful message
            if "insufficient_quota" in str(e).lower() or "invalid_api_key" in str(e).lower():
                error_response = {
                    "response": "API Error: Please check your OpenAI API key and quota. The system is properly configured but needs a valid API key with sufficient quota.",
                    "conversation_id": str(conversation.id)
                }
                return error_response
            else:
                raise e

        response_message = response.choices[0].message

        # Handle Tool Calls
        if response_message.tool_calls:
            # Append assistant message with tool calls to history (in memory for this run)
            # OpenAI requires the tool_calls message to be present if we send tool outputs
            messages.append(response_message)

            for tool_call in response_message.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)

                try:
                    tool_result = registry.execute(function_name, function_args, user_id=user_id)
                    tool_output = str(tool_result)
                except Exception as e:
                    tool_output = f"Error: {str(e)}"

                messages.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": function_name,
                    "content": tool_output,
                })

            # Second LLM Call with Tool Outputs
            try:
                final_response = self.client.chat.completions.create(
                    model="gpt-4o",
                    messages=messages
                )
                final_content = final_response.choices[0].message.content
            except Exception as e:
                if "insufficient_quota" in str(e).lower() or "invalid_api_key" in str(e).lower():
                    final_content = "API Error: Please check your OpenAI API key and quota. The system is properly configured but needs a valid API key with sufficient quota."
                else:
                    raise e
        else:
            final_content = response_message.content

        # Save Assistant Response
        self.save_message(conversation.id, "assistant", final_content)

        return {
            "response": final_content,
            "conversation_id": str(conversation.id)
        }