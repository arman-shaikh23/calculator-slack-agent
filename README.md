# AgentForge

![AgentForge Architecture](./ARCHITECTURE.md)

AgentForge is a production-ready, 100% free Multi-Tool AI Agent built from scratch. It uses a ReAct-style reasoning layer powered by the **NVIDIA NIM API** to autonomously select and execute tools to fulfill user requests.

## Features

- **Multi-Tool AI Agent**: Uses ReAct reasoning to autonomously select the right tool for the job.
- **Calculator Tool**: Evaluates mathematical expressions using a safe Python evaluator.
- **Web Search Tool**: Uses `duckduckgo-search` to fetch real-time information from the web (100% Free).
- **Slack Webhook Tool**: Sends notifications directly to Slack channels.
- **Streaming Support**: Real-time token generation via Server-Sent Events (SSE).
- **Premium UI**: Modern React frontend with Tailwind CSS, featuring glassmorphism, fluid animations, and markdown rendering.
- **Production Ready**: Robust error handling, comprehensive logging, exponential backoff retries, and clean architectural separation.



## Architecture

Please refer to the [ARCHITECTURE.md](./ARCHITECTURE.md) for detailed system flow, agent design, and sequence diagrams.

## Installation Guide

### Prerequisites
- Python 3.12+
- Node.js 18+

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/AgentForge.git
cd AgentForge
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```
Fill in the `.env` file with your NVIDIA API key and Slack Webhook URL.

### 3. Frontend Setup
```bash
cd frontend
npm install
```

## Running the Application

### Running Backend
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```
API will be available at `http://localhost:8000`

### Running Frontend
```bash
cd frontend
npm run dev
```
Frontend will be available at `http://localhost:5173`

## Environment Variables

| Variable | Description |
|----------|-------------|
| `NVIDIA_NIM_API_KEY` | Your free NVIDIA NIM API key from build.nvidia.com |
| `SLACK_WEBHOOK_URL` | Your Slack incoming webhook URL |

## API Documentation

- `POST /api/chat`: Non-streaming chat interaction
- `POST /api/chat/stream`: Streaming chat interaction (SSE)
- `POST /api/tools/calculator`: Direct tool endpoint
- `POST /api/tools/search`: Direct tool endpoint
- `POST /api/tools/slack`: Direct tool endpoint
- `DELETE /api/chat/memory`: Clears agent memory

## Folder Structure

```text
backend/
├── app/
│   ├── agent/       # Planner, Executor, Memory, Tool Selector
│   ├── config/      # Environment Configuration
│   ├── models/      # Pydantic Schemas
│   ├── routes/      # API Endpoints
│   ├── services/    # LLM Integration (NVIDIA NIM)
│   └── tools/       # Calculator, Search, Slack definitions
├── logs/            # Application Logs
├── requirements.txt
└── .env

frontend/
├── src/
│   ├── components/  # ChatInterface
│   ├── services/    # api.js
│   ├── App.jsx
│   └── index.css
├── package.json
└── tailwind.config.js
```

## Future Roadmap

- [ ] Add persistence via PostgreSQL / SQLite
- [ ] Add Authentication and User Management
- [ ] Support custom tool creation via UI
- [ ] Expand tool suite (Email, Calendar, File System)

## Troubleshooting

- **CORS Issues**: Ensure the frontend URL matches the CORS settings in `backend/app/main.py`.
- **NVIDIA Rate Limits**: The backend automatically implements exponential backoff for HTTP 429 status codes.
- **Search Failures**: DuckDuckGo may rate-limit aggressive queries. We handle this gracefully by informing the LLM of the failure so it can retry or apologize.
