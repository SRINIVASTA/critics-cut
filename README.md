# 🎬 Critic's Cut — Enterprise Film Intelligence

An enterprise multi-agent film intelligence platform built with **Google ADK (Agent Development Kit)**, **Gemini**, **FastAPI**, and **Streamlit**. Engineered with an `AgentTool` Director orchestrator, specialized subagents, Pydantic-validated `ToolContext` watchlist persistence, and 3-layer defense-in-depth security guardrails.

## About

**Critic's Cut** replaces monolithic single-prompt chatbots with a governed, modular multi-agent architecture. A central **Executive Director** coordinates specialized AI agents for film criticism, catalog/streaming research, and persistent watchlist management—while intercepting every model and tool call through turn-scoped prompt injection, PII redaction, and rate-limiting guardrails.

Built and maintained by [@SRINIVASTA](https://github.com/SRINIVASTA), this repository supports both single-process **Streamlit Cloud** deployment and decoupled **FastAPI + Docker + Cloud Run** enterprise hosting.

<img src="assets/desktop.png" alt="Critic's Cut Dashboard">

## Modules in this repo

| Module | Description |
| :--- | :--- |
| `agents/director.py` | Executive Director orchestrator using `AgentTool` wrappers to route and synthesize multi-specialist tasks in a single turn without delegation loops. |
| `agents/subagents.py` | Factory module assembling `critic_specialist` (film analysis & ratings), `catalog_specialist` (metadata & MCP tools), and `watchlist_specialist` (state management). |
| `security/callbacks.py` | 3-layer ADK middleware (`before_model`, `before_tool`, `after_model`) enforcing turn-scoped prompt injection blocking, PII scrubbing, and tool rate limits. |
| `tools/watchlist.py` | Stateful `ToolContext` watchlist manager supporting personal 1–10 ratings, watch statuses, and optional Redis cloud persistence. |
| `domain/schemas.py` | Strict Pydantic v2 I/O contracts (`WatchlistItem`, `ChatRequest`) enforcing field bounds and business rules. |
| `ui/streamlit_app.py` | Decoupled Streamlit web interface featuring masked API key entry, live Gemini model switching, and real-time subagent execution traces. |

### Architecture & Workflow

```mermaid
flowchart TD
    subgraph User_Interface_Layer["User Interface & Gateway Layer"]
        A["ui/streamlit_app.py<br>Streamlit Web Client"] e1@-->|"User Prompt + Session Context"| B["security/callbacks.py<br>Layer 1: before_model Guardrail"]
    end

    subgraph Orchestration_Layer["Google ADK Multi-Agent Orchestration"]
        B e2@-->|"Sanitized Prompt"| C["agents/director.py<br>Executive Film Director (AgentTool)"]
        C e3@-->|"Critique & Scoring"| D["critic_specialist<br>Thematic Analysis & Verdict /10"]
        C e4@-->|"Metadata & Streaming"| E["catalog_specialist<br>Cast, Runtime & Remote MCP"]
        C e5@-->|"Watchlist Mutations"| F["watchlist_specialist<br>Add, Rate, List & Remove"]
    end

    subgraph Governance_And_State_Layer["Tool Governance & Persistence Layer"]
        F e6@-->|"Validate Args & Limits"| G["security/callbacks.py<br>Layer 2: before_tool Guardrail"]
        G e7@-->|"Pydantic WatchlistItem"| H["tools/watchlist.py<br>ToolContext State / Upstash Redis"]
        D e8@-->|"Specialist Output"| I["security/callbacks.py<br>Layer 3: after_model Guardrail"]
        E e9@-->|"Specialist Output"| I
        H e10@-->|"Confirmed State"| I
        I e11@-->|"Audited Response"| A
    end

    e1@{ animate: true }
    e2@{ animate: true }
    e3@{ animate: true }
    e4@{ animate: true }
    e5@{ animate: true }
    e6@{ animate: true }
    e7@{ animate: true }
    e8@{ animate: true }
    e9@{ animate: true }
    e10@{ animate: true }
    e11@{ animate: true }
```

### Key Capabilities

* **Multi-Agent `AgentTool` Orchestration:** Combines film reviews, catalog lookups, and watchlist actions in a single cohesive turn with `RunConfig(max_llm_calls=10)` circuit-breaker protection.
* **3-Layer Defense-in-Depth Guardrails:** Turn-scoped detection blocks prompt-injection attempts and masks sensitive PII (`EMAIL`, `SSN`, `CREDIT_CARD`) before and after LLM execution.
* **Stateful Watchlist & Personal Scoring:** Tracks watch statuses (`want_to_watch`, `watching`, `completed`) and personal `1.0–10.0` ratings with automatic Redis persistence when `REDIS_URL` is configured.
* **Live Runtime Model Switcher:** Switch between active Gemini models (`gemini-3.5-flash-lite`, `gemini-4-hydrogen`, `gemini-3.8-flash`) directly from the sidebar without losing session history.

## Repository Structure

```text
critics-cut/
├── .github/
│   └── workflows/
│       └── ci.yml                 # Automated Ruff linting, Mypy type-checks & Pytest suite
├── config/
│   ├── __init__.py
│   └── settings.py                # Pydantic BaseSettings + Streamlit Secrets sync
├── deploy/
│   └── Dockerfile                 # Non-root slim production container
├── src/
│   └── critics_cut/
│       ├── api/                   # Enterprise FastAPI SSE gateway & Bearer auth
│       ├── agents/                # Director (AgentTool) & 3 specialist subagents
│       ├── domain/                # Pydantic schemas & domain enums
│       ├── prompts/               # Decoupled YAML system instructions
│       ├── security/              # 3-layer ADK callbacks & regex security policies
│       └── tools/                 # ToolContext watchlist & remote MCP registry
├── tests/
│   └── unit/
│       ├── test_security.py       # Unit tests for 3-layer guardrails & PII policies
│       └── test_watchlist.py      # Unit tests for Pydantic watchlist CRUD & ratings
├── ui/
│   └── streamlit_app.py           # Main Streamlit Cloud web interface
├── pyproject.toml                 # Package metadata & dev dependencies
├── requirements.txt               # Production dependencies
└── README.md
```

## Installation & Local Setup

You can clone and run **Critic's Cut** locally or deploy directly to Streamlit Community Cloud:

### 1. Clone the repository

```bash
git clone https://github.com
cd critics-cut
```

### 2. Set up Python environment

```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS / Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the root directory (`critics-cut/.env`) or enter your key directly in the app sidebar:

```env
GOOGLE_API_KEY=AIzaSy_your_actual_gemini_api_key_here
REDIS_URL=
MCP_SSE_URL=
```

### 4. Launch the application

```bash
streamlit run ui/streamlit_app.py
```

Open your browser and navigate to `http://localhost:8501`.

## License

This repository is licensed under the MIT License — Copyright (c) 2026 [SRINIVASTA](https://github.com/SRINIVASTA).

## Disclaimer

This project is intended for personal film discovery, watchlist management, and architectural demonstration of multi-agent AI governance. Users are responsible for securing their own API keys and verifying third-party catalog metadata.

## ⭐ Support & Contribution

If you clone, test, or build upon this repository, please consider giving it a **Star (⭐)** on GitHub—it helps others discover the project and supports continued development.

* **Found a bug or have an idea?** Open an [Issue](https://github.com).
* **Want to improve the code?** Feel free to **Fork** this repository and submit a Pull Request.

---

* **Lead Architect & Developer:** [Srinivasta](https://github.com/SRINIVASTA)

### 🌐 Let’s Connect

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/srinivas-t-a-557637119/)
[![Kaggle](https://img.shields.io/badge/Kaggle-20BEFF?style=for-the-badge&logo=kaggle&logoColor=white)](https://www.kaggle.com/srinivasta)
[![Email](https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:tasrinivass@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/SRINIVASTA)
[![Website](https://img.shields.io/badge/Website-000000?style=for-the-badge&logo=website&logoColor=white)](https://srinivasta.github.io)

💡 *Engineered with governed multi-agent orchestration and 3-layer security callbacks to bridge conversational AI with stateful enterprise reliability.*
