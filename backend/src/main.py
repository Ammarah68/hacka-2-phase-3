import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .database.session import init_db
from .api import routes

app = FastAPI(title="Todo AI Chatbot")

@app.on_event("startup")
def on_startup():
    init_db()

app.include_router(routes.router, prefix="/api")

# Frontend mounting
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) # backend/
parent_root = os.path.dirname(project_root) # project root
frontend_path = os.path.join(parent_root, "frontend")

if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

@app.get("/")
async def read_root():
    if os.path.exists(os.path.join(frontend_path, "index.html")):
        return FileResponse(os.path.join(frontend_path, "index.html"))
    return {"error": "Frontend not found"}
