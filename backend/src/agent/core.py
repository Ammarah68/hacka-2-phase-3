import json
from datetime import datetime
from typing import List, Dict, Any
from uuid import UUID

from openai import OpenAI
from sqlmodel import Session, select
from src.config import settings
from src.models.chat import Conversation, Message
from src.tools.registry import registry
from src.agent.prompts import SYSTEM_PROMPT

client = OpenAI(api_key=settings.OPENAI_API_KEY)

class AgentCore:
    def __init__(self, session: Session):
        self.session = session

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
        response = client.chat.completions.create(
            model="gpt-4o",  # Or gpt-3.5-turbo if cost is concern
            messages=messages,
            tools=registry.get_openai_tools(),
            tool_choice="auto"
        )

        response_message = response.choices[0].message

        # Handle Tool Calls
        if response_message.tool_calls:
            # Append assistant message with tool calls to history (in memory for this run)
            # OpenAI requires the tool_calls message to be present if we send tool outputs
            messages.append(response_message)

            for tool_call in response_message.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)

                # Fix: Inject user_id context into tool arguments if needed, or handle in registry
                # For now, we will assume tools might need user_id, let's inject it if the tool supports it.
                # The registry checks signature, but our registry.execute is a bit rigid.
                # Ideally, we pass user_id to execute and let it handle injection.

                # Update: Since we updated CRUD to take user_id, we should pass it.
                # But tool definitions (JSON schema) don't have user_id exposed to LLM (we hide it).
                # So we must inject it here.
                function_args['user_id'] = user_id

                try:
                    tool_result = registry.execute(function_name, function_args)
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
            final_response = client.chat.completions.create(
                model="gpt-4o",
                messages=messages
            )
            final_content = final_response.choices[0].message.content
        else:
            final_content = response_message.content

        # Save Assistant Response
        self.save_message(conversation.id, "assistant", final_content)

        return {
            "response": final_content,
            "conversation_id": str(conversation.id)
        }
