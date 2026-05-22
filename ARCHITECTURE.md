# HiveMind Outreach: System Architecture

## High-Level Flow
```
Lead Found -> Website Scraped -> AI Research Agent -> Pain Point Detection -> Message Strategy -> Personalized Message Generation -> Delivery Engine
```

## Tech Stack
- **Backend Framework**: FastAPI (Python)
- **AI Orchestration**: LangGraph
- **Local AI Inference**: Ollama (Qwen2.5-7B-Instruct or DeepSeek-R1-Distill-Llama-8B)
- **Web Scraping**: Playwright, BeautifulSoup4
- **Database**: PostgreSQL (via SQLAlchemy)
- **Vector Database**: Qdrant (Optional for memory/RAG later)

## Database Schema (PostgreSQL)
### `leads` Table
- `id` (UUID, Primary Key)
- `company_name` (String)
- `website` (String)
- `industry` (String)
- `score` (Integer)
- `status` (String)

### `outreach_messages` Table
- `id` (UUID, Primary Key)
- `lead_id` (UUID, Foreign Key)
- `message` (Text)
- `channel` (String)
- `sent_at` (DateTime)
- `reply_status` (String)

### `ai_analysis` Table
- `lead_id` (UUID, Foreign Key)
- `pain_points` (JSON)
- `summary` (Text)
- `opportunities` (JSON)
- `confidence_score` (Integer)

## API Structure (FastAPI)
- `POST /api/leads/process`
  - Accepts a single lead or a batch.
  - Initiates the LangGraph background worker.
- `GET /api/leads/{id}`
  - Retrieves lead status and generated outreach data.
