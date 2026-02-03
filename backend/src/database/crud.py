from typing import List, Optional
from uuid import UUID
from sqlmodel import Session, select
from src.models.todo import Todo

def add_todo(session: Session, title: str, description: Optional[str] = None, user_id: Optional[str] = None) -> Todo:
    """Add a new task to the todo list."""
    todo = Todo(title=title, description=description, user_id=user_id)
    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo

def list_todos(session: Session, status: Optional[str] = None, user_id: Optional[str] = None) -> List[Todo]:
    """List all tasks, optionally filtered by status ('completed' or 'pending') and user_id."""
    statement = select(Todo)

    if user_id:
        statement = statement.where(Todo.user_id == user_id)

    if status == "completed":
        statement = statement.where(Todo.is_completed == True)
    elif status == "pending":
        statement = statement.where(Todo.is_completed == False)
    # else return all

    results = session.exec(statement).all()
    return results

def update_todo(session: Session, task_id: str, title: Optional[str] = None, description: Optional[str] = None, is_completed: Optional[bool] = None, user_id: Optional[str] = None) -> Optional[Todo]:
    """Update a task's details. If user_id is provided, verifies ownership."""
    try:
        uuid_id = UUID(task_id)
    except ValueError:
        return None

    todo = session.get(Todo, uuid_id)
    if not todo:
        return None

    if user_id and todo.user_id != user_id:
        return None

    if title is not None:
        todo.title = title
    if description is not None:
        todo.description = description
    if is_completed is not None:
        todo.is_completed = is_completed

    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo

def delete_todo(session: Session, task_id: str, user_id: Optional[str] = None) -> bool:
    """Delete a task. If user_id is provided, verifies ownership."""
    try:
        uuid_id = UUID(task_id)
    except ValueError:
        return False

    todo = session.get(Todo, uuid_id)
    if not todo:
        return False

    if user_id and todo.user_id != user_id:
        return False

    session.delete(todo)
    session.commit()
    return True
