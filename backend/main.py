
import sys
import asyncio
from uuid import uuid4
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, Depends
from sqlalchemy.orm import Session
from mcp import StdioServerParameters

from backend.title_generator import generate_conversation_title
from backend.schemas import (
    ChatRequest,
    ChatResponse,
    ConversationResponse,
    MessageResponse
)

from backend.database.connection import SessionLocal
from backend.database.repository import ChatRepository

from backend.agents.assistant_agent import AIAssistantAgent
from backend.mcp_clients.multi_server_manager import MultiServerMCPManager


# --------------------------------------------------
# DATABASE DEPENDENCY
# --------------------------------------------------

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# --------------------------------------------------
# APPLICATION LIFESPAN
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):

    # Configure all MCP servers.
    server_configs = {

        "gmail": StdioServerParameters(
            command=sys.executable,
            args=["-m", "backend.mcp_servers.gmail_server.server"]
        ),

        "calendar": StdioServerParameters(
            command=sys.executable,
            args=["-m", "backend.mcp_servers.calendar_server.server"]
        ),

        "tasks": StdioServerParameters(
            command=sys.executable,
            args=["-m", "backend.mcp_servers.tasks_server.server"]
        ),

        "drive": StdioServerParameters(
            command=sys.executable,
            args=["-m", "backend.mcp_servers.drive_server.server"]
        )

    }

    # Initialize the multi-server MCP manager.
    manager = MultiServerMCPManager(server_configs)

    async with manager.connect_all():

        app.state.mcp_manager = manager

        # Store active AI assistant sessions.
        app.state.sessions = {}

        # Lock for individual conversations.
        app.state.session_locks = {}

        # Lock for initializing sessions.
        app.state.session_init_lock = asyncio.Lock()

        print("Gmail MCP Server connected.")
        print("Calendar MCP Server connected.")
        print("Google Tasks MCP Server connected.")
        print("Google Drive MCP Server connected.")
        print("All MCP servers connected successfully.")

        print("AI Personal Assistant is ready.")

        yield

    # Application shutdown.
    app.state.sessions.clear()
    app.state.session_locks.clear()

    print("AI Personal Assistant stopped.")


# --------------------------------------------------
# CREATE FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="AI Personal Assistant",
    description="An AI assistant powered by Gemini and MCP servers.",
    version="1.0.0",
    lifespan=lifespan
)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
async def health_check():

    return {
        "status": "ok",
        "message": "AI Personal Assistant backend is running"
    }


# --------------------------------------------------
# GET ALL CONVERSATIONS
# --------------------------------------------------

@app.get(
    "/conversations",
    response_model=list[ConversationResponse]
)
async def get_conversations(
    db: Session = Depends(get_db)
):

    repository = ChatRepository(db)

    conversations = repository.get_all_conversations()

    return [
        ConversationResponse(
            id=conversation.id,
            title=conversation.title,
            created_at=conversation.created_at
        )
        for conversation in conversations
    ]


# --------------------------------------------------
# CHAT ENDPOINT
# --------------------------------------------------

@app.post(
    "/chat",
    response_model=ChatResponse
)
async def chat(
    request: ChatRequest,
    http_request: Request,
    db: Session = Depends(get_db)
):

    session_id = request.session_id or str(uuid4())

    repository = ChatRepository(db)

    sessions = http_request.app.state.sessions
    session_locks = http_request.app.state.session_locks

    try:

        # Create or restore the agent for this conversation.
        async with http_request.app.state.session_init_lock:

            if session_id not in sessions:

                if len(sessions) >= 100:

                    raise HTTPException(
                        status_code=429,
                        detail="Session limit reached. Please try again later."
                    )

                conversation = repository.get_conversation(session_id)

                agent = AIAssistantAgent()

                if conversation is None:

                    conversation_title = generate_conversation_title(
                        request.message
                    )

                    repository.create_conversation(
                        session_id,
                        title=conversation_title
                    )

                    print(f"Created conversation: {session_id}")

                else:

                    # Restore conversation history after backend restart.
                    stored_messages = repository.get_messages(session_id)

                    agent.restore_history(stored_messages)

                    print(f"Restored conversation: {session_id}")

                sessions[session_id] = agent

                session_locks[session_id] = asyncio.Lock()

        agent = sessions[session_id]

        session_lock = session_locks[session_id]

        # Process one message at a time per conversation.
        async with session_lock:

            # Save user's message.
            repository.save_message(
                session_id,
                "user",
                request.message
            )

            # Send message to Gemini through MCP.
            response = await agent.chat(
                user_message=request.message,
                mcp_manager=http_request.app.state.mcp_manager
            )

            # Save assistant response.
            repository.save_message(
                session_id,
                "assistant",
                response
            )

        return ChatResponse(
            response=response,
            session_id=session_id
        )

    except HTTPException:
        raise

    except Exception as error:

        print(
            f"Chat endpoint error: {type(error).__name__}: {error}"
        )

        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your message."
        )


# --------------------------------------------------
# GET CONVERSATION MESSAGES
# --------------------------------------------------

@app.get(
    "/conversations/{session_id}/messages",
    response_model=list[MessageResponse]
)
async def get_conversation_messages(
    session_id: str,
    db: Session = Depends(get_db)
):

    repository = ChatRepository(db)

    conversation = repository.get_conversation(session_id)

    if conversation is None:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    messages = repository.get_messages(session_id)

    return [
        MessageResponse(
            id=message.id,
            role=message.role,
            content=message.content,
            created_at=message.created_at
        )
        for message in messages
    ]
