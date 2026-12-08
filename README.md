# AI Personal Assistant using MCP

An MCP-AI-Assistant built using **Python, FastAPI, Google Gemini, and the Model Context Protocol (MCP)**. It integrates multiple Google services through independent MCP servers, allowing users to interact with Gmail, Google Calendar, Google Tasks, and Google Drive using natural language.

The project demonstrates how LLMs can use external tools to perform real-world tasks instead of relying only on text generation.

## Features

- **AI-powered conversations:** Interact with Google Gemini using natural language.
- **MCP-based architecture:** Connect multiple independent MCP servers through a centralized MCP client manager.
- **Gmail integration:**
  - Search emails.
  - Retrieve email details.
  - Create email drafts.
  - List existing drafts.
- **Google Calendar integration:**
  - List calendar events.
  - Retrieve event details.
- **Google Tasks integration:**
  - Retrieve task lists.
  - List tasks.
  - Create tasks.
  - Complete tasks.
  - Delete tasks.
- **Google Drive integration:**
  - Search files.
  - Retrieve file metadata.
  - Read supported document contents, including PDFs, Google Docs, and plain-text files.
- **Conversation persistence:** Store conversations and messages in PostgreSQL.
- **Conversation history:** Restore previous conversations from the database.
- **Automatic conversation titles:** Generate titles for conversations.
- **Interactive frontend:** Use a Streamlit interface to interact with the assistant.

## Architecture

The application follows an MCP-based client-server architecture.

```text
                  User
                   |
                   v
          Streamlit Frontend
                   |
                   v
             FastAPI Backend
                   |
                   v
             Gemini AI Agent
                   |
          Gemini Tool Calling
                   |
                   v
          Multi-Server MCP Manager
                   |
       +-----------+-----------+-----------+
       |           |           |           |
       v           v           v           v
    Gmail       Calendar     Tasks        Drive
    MCP          MCP          MCP          MCP
    Server       Server       Server       Server
       |           |           |           |
       v           v           v           v
    Gmail API  Calendar API  Tasks API  Google Drive API

                   |
                   v
              PostgreSQL
          Conversations & Messages
```

### How it works

1. The user sends a natural-language request through the Streamlit frontend.
2. The request reaches the FastAPI backend.
3. The Gemini AI agent analyzes the request and determines whether an external tool is required.
4. The MCP client manager discovers available tools from the connected MCP servers.
5. Gemini selects the appropriate tool and generates its arguments.
6. The MCP manager routes the tool call to the relevant MCP server.
7. The MCP server executes the operation using the corresponding Google API.
8. The tool result is returned to Gemini.
9. Gemini generates a response using the returned information.
10. The conversation is saved in PostgreSQL and displayed in the frontend.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.12 |
| Frontend | Streamlit |
| Backend | FastAPI |
| AI Model | Google Gemini 2.5 Flash |
| AI Integration | Google GenAI SDK |
| Tool Integration | Model Context Protocol (MCP) |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| External APIs | Gmail, Google Calendar, Google Tasks, Google Drive |
| Authentication | Google OAuth 2.0 |
| Testing | Pytest |
| Environment Management | Python Virtual Environment |
| Version Control | Git and GitHub |

## Project Structure

```text
ai-mcp-personal-assistant/
│
├── backend/
│   ├── agents/
│   │   ├── assistant_agent.py
│   │   ├── llm_service.py
│   │   ├── tool_adapter.py
│   │   
│   │
│   ├── database/
│   │   ├── connection.py
│   │   ├── models.py
│   │   ├── repository.py
│   │  
│   │
│   ├── mcp_clients/
│   │   ├── client_manager.py
│   │   ├── multi_server_manager.py
│   │   
│   │
│   ├── mcp_servers/
│   │   ├── gmail_server/
│   │   │   ├── auth.py
│   │   │   ├── gmail_service.py
│   │   │   ├── server.py
│   │   │  
│   │   │
│   │   ├── calendar_server/
│   │   │   ├── auth.py
│   │   │   ├── calendar_service.py
│   │   │   ├── server.py
│   │   │   
│   │   │
│   │   ├── tasks_server/
│   │   │   ├── auth.py
│   │   │   ├── tasks_service.py
│   │   │   ├── server.py
│   │   │  
│   │   │
│   │   └── drive_server/
│   │       ├── auth.py
│   │       ├── drive_service.py
│   │       ├── server.py
│   │       
│   │
│   ├── main.py
│   ├── schemas.py
│   └── title_generator.py
│
├── frontend/
│   └── app.py
│
├── migrations/
│   ├── versions/
│   ├── env.py
│   ├── README
│   └── script.py.mako
│
├── .env
├── .gitignore
├── alembic.ini
├── requirements.txt
└── README.md
```

## Prerequisites

Before running the project, make sure you have:

- Python 3.12 or later.
- PostgreSQL installed and running.
- A Google AI Studio API key.
- A Google Cloud project.
- Gmail API enabled.
- Google Calendar API enabled.
- Google Tasks API enabled.
- Google Drive API enabled.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Sanika-Gajarishi/MCP-AI-Assistant.git
```

Navigate into the project:

```bash
cd ai-mcp-personal-assistant
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Add the following variables:

```env
GEMINI_API_KEY=your_gemini_api_key

DATABASE_URL=postgresql://username:password@localhost:5432/ai_mcp_assistant
```

Replace the placeholder values with your own credentials.

**Important:** Never upload your `.env` file or API keys to GitHub.

### 5. Configure PostgreSQL

Create a PostgreSQL database:

```sql
CREATE DATABASE ai_mcp_assistant;
```

Make sure the `DATABASE_URL` in your `.env` file matches your PostgreSQL username, password, host, port, and database name.

### 6. Run database migrations

From the project root, execute:

```powershell
alembic upgrade head
```

This applies the existing database migrations and creates the required conversation and message tables.

## Google OAuth Configuration

Each Google service has its own authentication configuration.

1. Open the [Google Cloud Console](https://console.cloud.google.com/).
2. Create or select a Google Cloud project.
3. Enable Gmail API, Google Calendar API, Google Tasks API, and Google Drive API.
4. Configure the OAuth consent screen.
5. Create OAuth 2.0 client credentials.
6. Download the OAuth client JSON file.
7. Place the appropriate `credentials.json` file inside each MCP server directory.

The expected locations are:

```text
backend/mcp_servers/gmail_server/credentials.json
backend/mcp_servers/calendar_server/credentials.json
backend/mcp_servers/tasks_server/credentials.json
backend/mcp_servers/drive_server/credentials.json
```

The application generates token files during OAuth authentication.

**Security:** Keep all OAuth credentials and token files private. They must never be committed to GitHub.

## Running the Application

The application has two main components: the FastAPI backend and the Streamlit frontend.

### 1. Start the backend

Open the first terminal in the project root:

```powershell
.venv\Scripts\Activate.ps1
```

Start FastAPI:

```powershell
python -m uvicorn backend.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

FastAPI Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

During startup, the backend initializes the MCP client manager and connects to the configured MCP servers.

### 2. Start the frontend

Open a second terminal in the project root:

```powershell
.venv\Scripts\Activate.ps1
```

Run Streamlit:

```powershell
streamlit run frontend/app.py
```

The frontend will open in your browser.

## API Endpoints

The FastAPI backend exposes the following application endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check backend health |
| GET | `/conversations` | Retrieve conversations |
| POST | `/chat` | Send a message to the AI assistant |
| GET | `/conversations/{session_id}/messages` | Retrieve conversation messages |

You can explore and test these endpoints through the Swagger UI at `/docs`.

## MCP Tools

The application uses separate MCP servers to expose Google service operations.

| MCP Server | Available Tools |
|---|---|
| Gmail | `search_emails`, `get_email`, `create_draft`, `list_drafts` |
| Calendar | `list_events`, `get_event` |
| Tasks | `get_task_lists`, `list_tasks`, `create_task`, `complete_task`, `delete_task` |
| Drive | `search_files`, `get_file_details`, `read_file` |

Each MCP server is responsible for its own service integration, while the multi-server MCP manager handles connections and tool routing.

## Testing

The project contains test files across the agent, database, MCP client, and individual MCP server modules.

Run the test suite from the project root:

```powershell
python -m pytest -v
```

To run tests for a particular module:

```powershell
python -m pytest backend/agents/ -v
```

```powershell
python -m pytest backend/database/ -v
```

```powershell
python -m pytest backend/mcp_clients/ -v
```

## Security Considerations

- API keys are stored in environment variables.
- Google authentication uses OAuth 2.0.
- OAuth credentials and token files are excluded from version control.
- The Gmail integration creates drafts; it does not expose an email-sending tool.
- Operations that modify Google Tasks should be handled carefully.
- Never expose database passwords, OAuth tokens, or API keys in logs or public repositories.

## Key Learning Outcomes

Building this project helped me understand:

- Designing an AI application using the Model Context Protocol.
- Implementing MCP clients and independent MCP servers.
- Connecting multiple external services through a centralized manager.
- Integrating Gemini function calling with dynamically discovered MCP tools.
- Building asynchronous APIs using FastAPI.
- Managing relational data using PostgreSQL and SQLAlchemy.
- Implementing database migrations using Alembic.
- Integrating Google services using OAuth 2.0.
- Building an interactive AI application using Streamlit.
- Organizing a modular Python backend and writing automated tests.

## Future Improvements

- Add support for more Google services.
- Improve document format support in Google Drive.
- Introduce explicit user confirmation workflows for sensitive actions.
- Add more advanced conversation management.
- Improve error handling and observability.
- Support additional MCP transport mechanisms.

## Author

**Sanika Gajarishi**

- GitHub: [Sanika-Gajarishi](https://github.com/Sanika-Gajarishi)

---

*Built with Python, FastAPI, Google Gemini, PostgreSQL, Streamlit, and the Model Context Protocol (MCP).* 