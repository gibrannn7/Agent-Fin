<div align="center">

# FIO (Financial Intelligence & ESG Orchestrator)
### *Enterprise-Grade Autonomous AI Agent for Financial Analysis*

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB.svg?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/Supabase-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white" alt="Supabase">
  <img src="https://img.shields.io/badge/Groq-f55036?style=for-the-badge&logo=groq&logoColor=white" alt="Groq">
  <img src="https://img.shields.io/badge/LangGraph-1C1C1C?style=for-the-badge&logo=openai&logoColor=white" alt="LangGraph">
  <img src="https://img.shields.io/badge/LangSmith-000000?style=for-the-badge&logo=chainlink&logoColor=white" alt="LangSmith">
  <img src="https://img.shields.io/badge/Brevo-009286?style=for-the-badge&logo=brevo&logoColor=white" alt="Brevo">
  <img src="https://img.shields.io/badge/Telegram-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white" alt="Telegram">
  <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas">
  <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker">
  <img src="https://img.shields.io/badge/Google_Cloud-4285F4?style=for-the-badge&logo=google-cloud&logoColor=white" alt="Google Cloud">
</p>

</div>

---

## 1. Project Identity & Vision

FIO (also known as Agent-Fin) is an autonomous, enterprise-grade AI system designed to extract, analyze, and logically reason over complex financial and ESG (Environmental, Social, Governance) metrics from dense PDF documents like Annual Reports. 

Built with scalability and transparency in mind, FIO serves B2B clients, financial analysts, and tech recruiters by showcasing a robust implementation of **Agentic AI workflows**, **Retrieval-Augmented Generation (RAG)**, and **Cloud-Native Deployment**.

---

## 2. Architecture Philosophy (The "Elite" Logic)

FIO is **not** a simple LLM wrapper. It employs a multi-agent LangGraph workflow to create an "AI Employee" equipped with logical instincts and safety mechanisms.

### The Auditor Node
Responsible for deconstructing PDFs and extracting metrics via Groq. Its defining feature is the generation of a **Chain-of-Thought (CoT) / Reasoning Path** for every extracted figure. This eliminates the "Black Box" nature of AI, ensuring that 100% of the data is **auditable** and traceable back to the source text.

### The Strategist Node (The Brain)
This node acts as the decision-maker and incorporates a strict **Human-in-the-Loop** defense mechanism:
- **High Confidence (Score > 0.85):** The report is deemed reliable, exported to an Excel file, summarized, and automatically distributed to investors via email (Brevo API).
- **Low Confidence (Score < 0.85):** If the AI is uncertain or detects low-quality inputs (e.g., corrupted PDFs), automated distribution is aborted. Instead, it triggers an instant alert to engineers via the Telegram API, mandating human intervention.

### Visual Workflow
FIO operates on a directed acyclic graph (DAG) powered by LangGraph:
1. **Input**: PDF URL via Webhook.
2. **Parsing**: LlamaParse converts layout to Markdown.
3. **Extraction**: Auditor Node extracts 10+ metrics with CoT.
4. **Validation**: Cross-checks data against historical patterns.
5. **Routing**: Strategist decides: Email (Investor) or Telegram (Dev).

> **Example of AI Reasoning (CoT):**
> *"To derive the Net Income of $1.5M, I located the 'Consolidated Statement of Comprehensive Income' on page 14, identified the 'Profit for the year' row, and matched it with the 2022 column."*

---

## 3. Key Technical Decisions

- **LlamaParse**: Selected as the primary parsing engine because standard PDF parsers (like PyPDF) fail to accurately extract dense, complex financial tables.
- **Groq API**: Chosen for its blistering inference speeds with Llama-3/Mixtral, making real-time streaming and heavy metric extraction possible in seconds.
- **FastAPI (Async & Streaming)**: Built fully asynchronously to prevent blocking the event loop. Uses `BackgroundTasks` for heavy extraction and Server-Sent Events (SSE) via `/process-report-stream` for real-time progress tracking.
- **Supabase (PostgreSQL)**: Acts as the core database and state tracker. Features a dedicated `system_logs` table to catch fatal errors gracefully, ensuring absolute system resilience.

---

## 4. Database Schema

The `supabase/migrations/00_init.sql` script creates 5 core tables carefully designed for full traceability:
- `financial_reports`: Main record and processing state.
- `extracted_metrics`: The "gold" data containing the exact metric values and their AI reasoning paths.
- `evaluation_metrics`: Golden dataset for AI accuracy testing and trend calculation.
- `company_metadata`: Contextual industry information and metadata.
- `system_logs`: The "Black Box" for infrastructure resilience, capturing every system event and error.

---

## 5. Prerequisites & Environment Setup

The system enforces strict configuration through a `.env` file validated by Pydantic `BaseSettings`. 

### Crucial Setup Quirks
> [!WARNING]
> Please pay attention to the following when setting up your `.env` file:
> - `TELEGRAM_CHAT_ID`: **MUST** be a numeric ID (e.g., `12345678`), **NOT** an alphanumeric username (`@username`).
> - `BREVO_SENDER_EMAIL`: **MUST** be an email address that has been fully verified in the Brevo Dashboard (Senders & Domains). Using unverified emails will result in a 400 Unauthorized error.

### `.env` Template
Copy `.env.example` to `.env` and fill in your credentials:
```env
# Core API Keys
GROQ_API_KEY=your_groq_key
LLAMA_CLOUD_API_KEY=your_llama_parse_key

# Supabase Configurations
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key

# Integrations
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=numeric_chat_id
BREVO_API_KEY=your_brevo_key
BREVO_SENDER_EMAIL=verified_sender@example.com

# Observability & Tracing
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls__your_key_here
LANGCHAIN_PROJECT=FIO-Analysis

# Security
X_API_KEY=fio-webhook-secret-2026
```

---

## 6. Installation & Running Locally

This project uses `uv` for ultra-fast, modern Python package management.

### 1. Clone the repository
```bash
git clone https://github.com/your-username/Agent-Fin.git
cd Agent-Fin
```

### 2. Set up the Database
Execute the SQL script located at `supabase/migrations/00_init.sql` inside your Supabase project's SQL Editor to instantiate the 5 core tables.

### 3. Install dependencies and run using `uv`
```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies from pyproject.toml
uv pip install -e .

# Run the FastAPI server
uvicorn app.main:app --reload --port 8000
```

---

## 7. Testing the Endpoints

FIO exposes secure Webhook APIs protected by an `X-API-KEY`.

### Endpoint 1: Background Audit Trigger
Triggers the workflow in the background.

```bash
curl -X POST "http://localhost:8000/api/v1/audit/process-report" \
     -H "X-API-KEY: fio-webhook-secret-2026" \
     -H "Content-Type: application/json" \
     -d '{
           "company_name": "Absa Group",
           "report_year": 2023,
           "report_type": "ESG",
           "pdf_url": "https://example.com/absa_esg_2023.pdf"
         }'
```

### Endpoint 2: Real-time Streaming (SSE)
Returns Server-Sent Events (SSE) representing the live progression of the LangGraph multi-agent workflow.

```bash
curl -X POST "http://localhost:8000/api/v1/audit/process-report-stream" \
     -H "X-API-KEY: fio-webhook-secret-2026" \
     -H "Content-Type: application/json" \
     -d '{
           "company_name": "Absa Group",
           "report_year": 2023,
           "report_type": "ESG",
           "pdf_url": "https://example.com/absa_esg_2023.pdf"
         }'
```

---

## 8. Deployment (Google Cloud Run)

FIO is designed to be **Cloud-Native** and serverless. The inclusion of Docker is the heartbeat of our deployment.

- **Multi-stage Dockerfile**: Utilizes `python:3.12-slim` alongside `uv` to drastically minimize image size and build times. Google Cloud uses this Dockerfile to build the Container Image on their cloud infrastructure.
- **Dynamic Port Injection**: The container listens to the port provided by Cloud Run via environment variables (`--port ${PORT:-8080}`).
- **CI/CD**: Automatically deployed using GitHub Actions (`.github/workflows/deploy.yml`) upon pushing to the `main` branch.

To deploy manually via Google Cloud CLI:
```bash
gcloud run deploy fio-backend \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="GROQ_API_KEY=...,SUPABASE_URL=..."
```

---
*Built with logic, transparency, and scalability for the next generation of financial analysis.*