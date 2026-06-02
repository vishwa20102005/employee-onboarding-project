# 🚀 AI Employee Onboarding Copilot

> **Enterprise-Grade AI-Powered Onboarding Assistant** — RAG · Skill Gap Analysis · Learning Recommendations · Mentor Matching

[![CI/CD](https://github.com/vishwa20102005/employee-onboarding-project/actions/workflows/deploy.yml/badge.svg)](https://github.com/vishwa20102005/employee-onboarding-project/actions)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green.svg)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35-red.svg)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [Docker Setup](#-docker-setup)
- [Azure Deployment](#-azure-deployment)
- [API Documentation](#-api-documentation)
- [Environment Variables](#-environment-variables)
- [Running Tests](#-running-tests)
- [Screenshots](#-screenshots)
- [Future Enhancements](#-future-enhancements)

---

## 🎯 Overview

Large organizations lose millions in productivity due to ineffective employee onboarding. New hires struggle to:
- Find HR policies and procedures quickly
- Understand what they need to learn for their role
- Identify skill gaps and access relevant training
- Connect with the right mentor for guidance

The **AI Employee Onboarding Copilot** solves all of this with a Generative AI-powered application that provides:

| Feature | Description |
|---------|-------------|
| 💬 **RAG Chatbot** | Ask HR policy questions — get instant, cited answers |
| 🗺️ **Onboarding Plans** | Personalised 30-60-90 day roadmaps |
| 📊 **Skill Gap Analysis** | Visual comparison of current vs required skills |
| 📚 **Learning Recommendations** | AI-curated courses and certifications |
| 🤝 **Mentor Matching** | AI-powered matching based on skills and goals |
| ⚙️ **Admin Dashboard** | Analytics, employee management, document control |

---

## ✨ Features

### Module 1 — JWT Authentication
- Employee registration and login
- Bcrypt password hashing
- JWT access + refresh tokens
- Role-Based Access Control (Employee / HR / Admin)

### Module 2 — Multi-PDF Knowledge Base
- Upload unlimited HR policy PDFs
- Automatic text extraction, chunking, embedding
- FAISS vector store for semantic search
- Supports HR policies, handbooks, security docs, training materials

### Module 3 — RAG Chatbot
- LangChain + Azure OpenAI + FAISS retrieval
- Per-session conversation memory (last 10 exchanges)
- Source citations and confidence scores
- 1-5 star feedback system
- Chat history with PDF export

### Module 4 — 30-60-90 Day Plan Generator
- Personalised by name, role, department, experience, skills
- Three structured phases with objectives, meetings, resources, milestones
- PDF export (professional branded report)

### Module 5 — Skill Gap Analysis
- Compare current skills vs role requirements
- Visual gauge + radar chart with Plotly
- Deterministic fallback knowledge base for 8+ roles
- PDF export

### Module 6 — Learning Recommendation Engine
- Tiered recommendations (Beginner / Intermediate / Advanced)
- Platform, duration, priority labels
- Role-specific certifications (Azure, AWS, Google Cloud)
- Static catalogue + LLM-generated paths

### Module 7 — Internal Resource Recommendations
- Department-aware document suggestions
- Knowledge base search

### Module 8 — Mentor Matching System
- Skill-overlap scoring algorithm
- Department and experience gap factors
- LLM-enhanced ranking (deterministic fallback)
- Top-5 ranked mentor cards with match scores

### Module 9 — Employee Dashboard
- KPI cards: documents, queries, plans, skill match
- Plotly bar chart (chat activity) + gauge (skill score)
- Recent query history

### Module 10 — Admin Dashboard
- Employee management (view, search, delete)
- Document management (upload, list, delete)
- Analytics: department pie chart, recent queries
- Mentor CRUD

### Modules 11-16
- Email notifications (welcome, mentor assignment, progress reports)
- PDF export (chat history, plans, skill gap reports)
- Docker + docker-compose
- GitHub Actions CI/CD (lint → test → build → deploy)
- Azure App Service deployment scripts

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Streamlit Frontend                    │
│  (Login · Dashboard · Chatbot · Plans · Skills · Admin) │
└────────────────────────┬────────────────────────────────┘
                         │ REST API (JSON)
┌────────────────────────▼────────────────────────────────┐
│                  FastAPI Backend                         │
│  auth/ · document/ · chat/ · onboarding/ · skills/      │
│  mentors/ · admin/                                       │
└──────┬──────────────────────────────────────┬───────────┘
       │                                      │
┌──────▼──────┐                    ┌──────────▼──────────┐
│  SQLite /   │                    │  FAISS Vector Store  │
│ PostgreSQL  │                    │  (PDF embeddings)    │
└─────────────┘                    └──────────────────────┘
       │                                      │
┌──────▼──────────────────────────────────────▼──────────┐
│              LangChain + Azure OpenAI                   │
│     RAG Pipeline · LLM · Embeddings · Memory           │
└─────────────────────────────────────────────────────────┘
```

---

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Streamlit 1.35, Plotly 5.22 |
| **Backend** | FastAPI 0.111, Uvicorn |
| **Database** | SQLite (dev) / PostgreSQL 15 (prod) |
| **ORM** | SQLAlchemy 2.0 |
| **AI / LLM** | Azure OpenAI GPT-4 / OpenAI |
| **Embeddings** | Azure OpenAI text-embedding-ada-002 |
| **RAG Framework** | LangChain 0.2 |
| **Vector Store** | FAISS |
| **Auth** | JWT (python-jose) + bcrypt (passlib) |
| **PDF** | ReportLab, pypdf |
| **DevOps** | Docker, GitHub Actions |
| **Cloud** | Azure App Service, Azure OpenAI |

---

## 📁 Project Structure

```
employee-onboarding-copilot/
├── main.py                          # FastAPI entry point
├── requirements.txt
├── .env.example                     # Environment template
├── Dockerfile                       # Backend container
├── Dockerfile.frontend              # Frontend container
├── docker-compose.yml               # Full stack
├── conftest.py                      # Pytest configuration
│
├── backend/
│   ├── config.py                    # Settings (pydantic-settings)
│   ├── auth/
│   │   ├── security.py              # JWT, bcrypt, RBAC
│   │   ├── schemas.py               # Pydantic schemas
│   │   └── routes.py                # /auth endpoints
│   ├── database/
│   │   ├── connection.py            # SQLAlchemy session
│   │   └── models.py                # ORM models
│   ├── document_routes.py           # /documents endpoints
│   ├── chat_routes.py               # /chat endpoints
│   ├── onboarding_routes.py         # /onboarding endpoints
│   ├── skill_routes.py              # /skills endpoints
│   ├── mentor_routes.py             # /mentors endpoints
│   └── admin_routes.py              # /admin endpoints
│
├── rag/
│   ├── llm_factory.py               # Azure/OpenAI/Mock LLM factory
│   ├── document_processor.py        # PDF → FAISS pipeline
│   └── chatbot.py                   # RAG chatbot with memory
│
├── onboarding_engine/
│   └── onboarding_engine.py         # 30-60-90 plan generator
│
├── skill_gap_engine/
│   └── skill_gap_engine.py          # Skill gap analyser
│
├── learning_engine/
│   └── learning_engine.py           # Learning path recommender
│
├── mentor_engine/
│   └── mentor_engine.py             # AI mentor matcher
│
├── analytics/
│   ├── pdf_export.py                # Professional PDF reports
│   └── email_service.py             # SMTP notifications
│
├── frontend/
│   ├── app.py                       # Streamlit main + auth
│   └── pages/
│       ├── dashboard.py             # Employee overview
│       ├── chatbot.py               # HR Assistant chat
│       ├── onboarding.py            # Plan generator
│       ├── skills.py                # Skill gap analysis
│       ├── learning.py              # Learning path
│       ├── mentors.py               # Mentor matching
│       ├── documents.py             # Document manager
│       └── admin.py                 # Admin panel
│
├── tests/
│   ├── test_auth.py                 # Auth endpoint tests
│   └── test_engines.py              # Engine unit tests
│
├── documents/                       # Uploaded PDFs (gitignored)
├── vectorstore/                     # FAISS index (gitignored)
└── .github/workflows/deploy.yml     # CI/CD pipeline
```

---

## ⚡ Quick Start

### Prerequisites
- Python 3.11+
- pip

### 1. Clone the repository
```bash
git clone https://github.com/your-org/employee-onboarding-copilot.git
cd employee-onboarding-copilot
```

### 2. Create virtual environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
cp .env.example .env
# Edit .env — add your Azure OpenAI keys (or leave blank for MOCK mode)
```

### 5. Start the backend
```bash
uvicorn main:app --reload --port 8000
```

### 6. Start the frontend (new terminal)
```bash
streamlit run frontend/app.py
```

### 7. Open in browser
- **Frontend:** http://localhost:8501
- **API Docs:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

> **No API keys?** The app runs in **MOCK mode** automatically — all features work with deterministic AI responses, perfect for demos!

---

## 🐳 Docker Setup

```bash
# Copy and configure env
cp .env.example .env

# Start all services (backend + frontend + PostgreSQL)
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

Services:
| Service | URL |
|---------|-----|
| Frontend | http://localhost:8501 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| PostgreSQL | localhost:5432 |

---

## ☁️ Azure Deployment

### Required Azure Services
1. **Azure App Service** (Backend + Frontend)
2. **Azure OpenAI** (GPT-4 + text-embedding-ada-002)
3. **Azure Database for PostgreSQL** (Flexible Server)
4. **Azure Blob Storage** (optional, for document storage)

### Deployment via GitHub Actions

Set the following **GitHub Secrets**:

| Secret | Description |
|--------|-------------|
| `AZURE_CREDENTIALS` | Service principal JSON |
| `AZURE_BACKEND_APP_NAME` | App Service name for backend |
| `AZURE_FRONTEND_APP_NAME` | App Service name for frontend |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI API key |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint URL |
| `DATABASE_URL` | PostgreSQL connection string |
| `JWT_SECRET` | Production JWT secret |

Push to `main` branch to trigger automatic deployment.

---

## 📡 API Documentation

All endpoints are prefixed with `/api`. Interactive docs available at `/docs`.

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/auth/register` | Register new employee | Public |
| POST | `/api/auth/login` | Login, get JWT tokens | Public |
| POST | `/api/auth/refresh` | Refresh access token | Public |
| GET | `/api/auth/profile` | Get current user profile | Employee |
| POST | `/api/documents/upload` | Upload and index PDF | Admin/HR |
| GET | `/api/documents/` | List all documents | Employee |
| DELETE | `/api/documents/{id}` | Delete document | Admin/HR |
| POST | `/api/chat/ask` | Ask HR question (RAG) | Employee |
| GET | `/api/chat/history` | Get chat history | Employee |
| POST | `/api/chat/feedback` | Rate a response | Employee |
| POST | `/api/onboarding/generate-plan` | Generate 30-60-90 plan | Employee |
| GET | `/api/onboarding/my-plans` | Get my plans | Employee |
| POST | `/api/skills/analyze-gap` | Analyse skill gap | Employee |
| POST | `/api/skills/learning-recommendations` | Get learning path | Employee |
| GET | `/api/mentors/` | List mentors | Employee |
| POST | `/api/mentors/match` | AI mentor matching | Employee |
| GET | `/api/admin/employees` | List all employees | Admin |
| GET | `/api/admin/analytics/overview` | System analytics | Admin |

---

## 🔐 Environment Variables

See `.env.example` for the full list. Key variables:

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | No* | SQLite default; PostgreSQL for prod |
| `JWT_SECRET` | **Yes** | Change in production! |
| `AZURE_OPENAI_API_KEY` | No* | Enables live AI mode |
| `AZURE_OPENAI_ENDPOINT` | No* | Azure OpenAI resource URL |
| `OPENAI_API_KEY` | No* | Alternative to Azure |

> *If neither OpenAI key is set, app runs in **MOCK mode** automatically.

---

## 🧪 Running Tests

```bash
# Run all tests
pytest tests/ -v

# With coverage report
pytest tests/ -v --cov=. --cov-report=html

# Run specific test file
pytest tests/test_auth.py -v
pytest tests/test_engines.py -v
```

Tests use an in-memory SQLite database — no external services needed.

---

## 📸 Screenshots

> Screenshots will be added after first deployment.

| Page | Description |
|------|-------------|
| Login/Register | Glassmorphic auth with dark gradient |
| Dashboard | KPI cards, Plotly charts |
| HR Chatbot | Chat bubbles with source citations |
| Skill Gap | Gauge + radar chart |
| Learning Path | Tiered course cards |
| Mentor Matching | AI-ranked mentor cards |
| Admin Panel | Analytics + management |

---

## 🚀 Future Enhancements

- [ ] **Azure Blob Storage** for PDF storage at scale
- [ ] **Redis** for production-grade session memory
- [ ] **Real-time notifications** via WebSockets
- [ ] **Multi-language support** (i18n)
- [ ] **Video/Audio onboarding content** indexing
- [ ] **Manager dashboard** with team onboarding tracking
- [ ] **Slack/Teams integration** for chatbot
- [ ] **LLM fine-tuning** on company-specific data
- [ ] **Analytics ML** — predict onboarding success

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">
  <p>Built with ❤️ using FastAPI, Streamlit, LangChain, and Azure OpenAI</p>
  <p>⭐ Star this repo if it helped you!</p>
</div>
