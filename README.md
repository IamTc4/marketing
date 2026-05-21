# AI Sales Intelligence Agent

An agent that scrapes a prospect company's website, LinkedIn, and news — then auto-generates a personalized outreach email + talking points for a salesperson.

## Tech Stack
* **LangGraph** (Orchestration)
* **Tavily** (Web search/scraping)
* **GPT-4o** via LangChain (Generation)
* **FastAPI** (Backend)

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables**
   Create a `.env` file in the root directory (or export them in your terminal) with the following keys:
   ```
   TAVILY_API_KEY=your_tavily_api_key
   OPENAI_API_KEY=your_openai_api_key
   ```

3. **Run the Server**
   Start the FastAPI server using Uvicorn:
   ```bash
   python main.py
   ```
   Or explicitly using uvicorn:
   ```bash
   uvicorn main:app --reload
   ```

## Testing the Endpoint

You can test the API by making a POST request to `/generate-outreach`.

Example using `curl`:
```bash
curl -X POST "http://127.0.0.0:8000/generate-outreach" \
     -H "Content-Type: application/json" \
     -d '{"company_name": "OpenAI"}'
```

Alternatively, visit `http://localhost:8000/docs` to use the interactive Swagger UI.
