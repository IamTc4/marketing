import os
from typing import TypedDict, Annotated, List, Dict, Any
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI
from tavily import TavilyClient

# Define the state for the agent
class AgentState(TypedDict):
    company_name: str
    messages: Annotated[list[BaseMessage], add_messages]
    company_info: str
    news_info: str
    linkedin_info: str
    final_email: str
    talking_points: str

def get_tavily_client():
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        print("Warning: TAVILY_API_KEY not found in environment")
        return None
    return TavilyClient(api_key=api_key)

def search_company_info(state: AgentState) -> Dict[str, Any]:
    print(f"Searching company info for: {state['company_name']}")
    client = get_tavily_client()
    if not client:
        return {"company_info": "Tavily API key not configured."}

    query = f"What does the company {state['company_name']} do? What is their main product, target audience, and value proposition?"
    try:
        response = client.search(query=query, search_depth="advanced")
        results = "\n".join([r.get("content", "") for r in response.get("results", [])])
        return {"company_info": results}
    except Exception as e:
        print(f"Error searching company info: {e}")
        return {"company_info": f"Error retrieving info: {str(e)}"}

def search_news_info(state: AgentState) -> Dict[str, Any]:
    print(f"Searching news info for: {state['company_name']}")
    client = get_tavily_client()
    if not client:
        return {"news_info": "Tavily API key not configured."}

    query = f"Recent news, press releases, or major announcements for the company {state['company_name']} in the last 6 months."
    try:
        response = client.search(query=query, search_depth="basic", max_results=3, topic="news")
        results = "\n".join([r.get("content", "") for r in response.get("results", [])])
        return {"news_info": results}
    except Exception as e:
        print(f"Error searching news info: {e}")
        return {"news_info": f"Error retrieving news: {str(e)}"}

def search_linkedin_info(state: AgentState) -> Dict[str, Any]:
    print(f"Searching LinkedIn info for: {state['company_name']}")
    client = get_tavily_client()
    if not client:
        return {"linkedin_info": "Tavily API key not configured."}

    query = f"site:linkedin.com/company/ {state['company_name']} about section, leadership, and company size"
    try:
        response = client.search(query=query, search_depth="basic", max_results=3)
        results = "\n".join([r.get("content", "") for r in response.get("results", [])])
        return {"linkedin_info": results}
    except Exception as e:
        print(f"Error searching LinkedIn info: {e}")
        return {"linkedin_info": f"Error retrieving LinkedIn info: {str(e)}"}


from langgraph.graph import StateGraph, START, END
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

class OutputSchema(BaseModel):
    email: str = Field(description="The personalized outreach email")
    talking_points: str = Field(description="A bulleted list of 3-5 talking points for a salesperson")

def generate_output(state: AgentState) -> Dict[str, Any]:
    print(f"Generating output for: {state['company_name']}")
    llm = ChatOpenAI(model="gpt-4o", temperature=0.7)

    # We use structured output to get both the email and talking points separately
    structured_llm = llm.with_structured_output(OutputSchema)

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert B2B sales development representative (SDR) and researcher.
Your task is to analyze the gathered information about a prospect company and generate:
1. A highly personalized, concise outreach email (max 150 words) that focuses on value and their recent activities.
2. A list of 3-5 sharp, relevant talking points a salesperson can use on a discovery call.

Use the following information:
Company Info: {company_info}
Recent News: {news_info}
LinkedIn Info: {linkedin_info}
"""),
        ("human", "Generate the outreach email and talking points for {company_name}.")
    ])

    chain = prompt | structured_llm

    try:
        result = chain.invoke({
            "company_info": state.get("company_info", "No information found."),
            "news_info": state.get("news_info", "No recent news found."),
            "linkedin_info": state.get("linkedin_info", "No LinkedIn information found."),
            "company_name": state["company_name"]
        })

        return {
            "final_email": result.email,
            "talking_points": result.talking_points
        }
    except Exception as e:
        print(f"Error generating output: {e}")
        return {
            "final_email": f"Error generating email: {str(e)}",
            "talking_points": "Error generating talking points."
        }

def build_graph():
    # Define a new graph
    workflow = StateGraph(AgentState)

    # Define the nodes we will route between
    workflow.add_node("search_company", search_company_info)
    workflow.add_node("search_news", search_news_info)
    workflow.add_node("search_linkedin", search_linkedin_info)
    workflow.add_node("generate", generate_output)

    # We want to run the searches in parallel
    workflow.add_edge(START, "search_company")
    workflow.add_edge(START, "search_news")
    workflow.add_edge(START, "search_linkedin")

    # Once all searches finish, they all go to the generate node
    workflow.add_edge("search_company", "generate")
    workflow.add_edge("search_news", "generate")
    workflow.add_edge("search_linkedin", "generate")

    # And finally from generate to END
    workflow.add_edge("generate", END)

    # Compile the graph
    app = workflow.compile()

    return app
