import os
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config.settings import settings
from app.routes import chat_routes, tool_routes

# Configure logging
log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs")
os.makedirs(log_dir, exist_ok=True)

# Basic logging config
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(log_dir, "app.log")),
        logging.FileHandler(os.path.join(log_dir, "error.log")),
        logging.StreamHandler()
    ]
)

# Agent-specific logger
agent_logger = logging.getLogger("agent")
agent_handler = logging.FileHandler(os.path.join(log_dir, "agent.log"))
agent_handler.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
agent_logger.addHandler(agent_handler)
agent_logger.setLevel(logging.INFO)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Multi-Tool AI Agent API",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logging.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred."}
    )

# Routers
app.include_router(chat_routes.router, prefix=settings.API_V1_STR)
app.include_router(tool_routes.router, prefix=settings.API_V1_STR)

@app.get("/")
def read_root():
    return {"message": "Welcome to AgentForge API"}
