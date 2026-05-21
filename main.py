from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(
    title="AI Sales Intelligence Agent",
    description="An agent that scrapes a prospect company's info and auto-generates a personalized outreach email + talking points.",
    version="1.0.0"
)

class OutreachRequest(BaseModel):
    company_name: str

class OutreachResponse(BaseModel):
    company_name: str
    email: str
    talking_points: str

@app.get("/")
def read_root():
    return {"message": "Welcome to the AI Sales Intelligence Agent API."}

from agent import build_graph

# Initialize the LangGraph agent
agent_app = build_graph()

@app.post("/generate-outreach", response_model=OutreachResponse)
async def generate_outreach(request: OutreachRequest):
    try:
        # Initial state for the agent
        initial_state = {
            "company_name": request.company_name,
            "messages": [],
            "company_info": "",
            "news_info": "",
            "linkedin_info": "",
            "final_email": "",
            "talking_points": ""
        }

        # Invoke the LangGraph workflow
        # The agent will run the search nodes and then the generate node
        final_state = await agent_app.ainvoke(initial_state)

        return OutreachResponse(
            company_name=request.company_name,
            email=final_state.get("final_email", ""),
            talking_points=final_state.get("talking_points", "")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
