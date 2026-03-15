# AI Interview Platform (Local, Ollama-Powered)

This project is a **local-only AI Interview Platform** that performs:

- **Resume screening**
- **Dynamic AI-driven interviews**
- **Coding interviews and evaluation**
- **Candidate ranking**
- **Recruiter dashboard and candidate UI (Streamlit)**

LLM inference is done **entirely via Ollama** – no external paid APIs.

---

## Tech Stack

- **Backend**: Python, FastAPI, SQLAlchemy, SQLite
- **AI / Orchestration**: Ollama, LangChain-style prompts (custom wrapper)
- **Frontend**: Streamlit (candidate UI + recruiter dashboard)
- **Database**: SQLite (`ai_interview.db`)

---

## Project Structure

```text
ai_interview_bot/
  backend/
    app/
      main.py
      config.py
      database.py
    api/
      interview_routes.py
      candidate_routes.py
    agents/
      interviewer_agent.py
      coding_interviewer_agent.py
      evaluation_agent.py
      resume_screening_agent.py
      ranking_agent.py
    llm/
      ollama_client.py
      prompt_templates.py
    interview_engine/
      interview_manager.py
      conversation_memory.py
    models/
      candidate_models.py
      interview_models.py
    storage/
      candidate_repository.py
      interview_repository.py
  frontend/
    candidate_interview.py
    recruiter_dashboard.py
  data/
    resumes/
    transcripts/
  requirements.txt
  README.md
```

---

## Prerequisites

1. **Python 3.10+**
2. **Ollama** installed and running
3. Pull the required models:

```bash
ollama pull llama3
ollama pull mistral
ollama pull deepseek-coder
```

The default model is `llama3` (configurable in `backend/app/config.py`).

---

## Setup

From the project root (`ai_interview_bot`):

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

## Running the Backend

Start the FastAPI backend (Uvicorn):

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`.

Health check:

```bash
curl http://localhost:8000/health
```

---

## Running the Frontend UIs

From the project root:

### Candidate Interview UI

```bash
streamlit run frontend/candidate_interview.py
```

### Recruiter Dashboard

```bash
streamlit run frontend/recruiter_dashboard.py
```

Both UIs expect the backend at `http://localhost:8000`.

---

## Core API Endpoints

### Candidate Management

- **Create candidate**

```bash
curl -X POST http://localhost:8000/candidate/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice", "email": "alice@example.com", "role": "Backend Engineer", "skills": "Python, FastAPI"}'
```

- **Upload resume**

```bash
curl -X POST "http://localhost:8000/candidate/resume/upload/1" \
  -F "file=@/path/to/resume.pdf"
```

- **Get candidate report**

```bash
curl http://localhost:8000/candidate/report/1
```

- **Get ranking**

```bash
curl http://localhost:8000/candidate/ranking
```

### Interview Flow

- **Start interview**

```bash
curl -X POST http://localhost:8000/interview/start \
  -H "Content-Type: application/json" \
  -d '{"candidate_id": 1}'
```

- **Submit answer**

```bash
curl -X POST http://localhost:8000/interview/answer \
  -H "Content-Type: application/json" \
  -d '{"interview_id": 1, "answer": "My answer to your question..."}'
```

- **End interview and get evaluation**

```bash
curl -X POST http://localhost:8000/interview/end \
  -H "Content-Type: application/json" \
  -d '{"interview_id": 1}'
```

---

## Error Handling & Logging

- If **Ollama** is not running or the model is missing, API endpoints that depend on LLMs return `503 Service Unavailable` with a descriptive message.
- Backend uses basic structured logging (`logging` module) with timestamps and log levels.

---

## Notes

- All LLM calls go through `backend/llm/ollama_client.py` and use the local Ollama HTTP API (`http://localhost:11434/api/generate`).
- Conversation memory for interviews is stored in memory during the session and persisted to SQLite as a full transcript.
- This codebase is intentionally modular so you can:
  - Swap models (via config)
  - Extend prompt templates
  - Add more sophisticated ranking or evaluation logic.

