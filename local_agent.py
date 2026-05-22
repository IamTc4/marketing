from typing import TypedDict, Annotated, List, Dict, Any
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
from langchain_community.chat_models import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
import json
import asyncio
from scraping import scrape_website_text

class LeadState(TypedDict):
    company_name: str
    website_url: str
    messages: Annotated[list[BaseMessage], add_messages]
    scraped_data: str
    pain_points: List[str]
    opportunities: List[str]
    final_message: str

async def scrape_node(state: LeadState) -> Dict[str, Any]:
    print(f"Scraping website for {state['company_name']}: {state['website_url']}")
    scraped_text = await scrape_website_text(state['website_url'])
    return {"scraped_data": scraped_text}

def research_node(state: LeadState) -> Dict[str, Any]:
    print(f"Analyzing {state['company_name']}")
    # We use Qwen2.5 (qwen2.5:7b) via local Ollama inference
    # If the model is not pulled, it will fail.
    llm = ChatOllama(model="qwen2.5:7b", temperature=0.1)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert AI business analyst. Analyze the following scraped website data to determine possible business pain points and AI automation opportunities. Return a JSON object with 'pain_points' (list of strings) and 'opportunities' (list of strings)."),
        ("human", "Company Name: {company_name}\n\nWebsite Data: {scraped_data}")
    ])

    chain = prompt | llm

    try:
        response = chain.invoke({
            "company_name": state["company_name"],
            "scraped_data": state.get("scraped_data", "")
        })
        # Try parsing JSON out of text response (Ollama chat models usually wrap in text)
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        data = json.loads(content)
        return {
            "pain_points": data.get("pain_points", []),
            "opportunities": data.get("opportunities", [])
        }
    except Exception as e:
        print(f"Error in research node: {e}")
        return {"pain_points": ["Could not parse pain points"], "opportunities": ["Could not parse opportunities"]}

def personalize_node(state: LeadState) -> Dict[str, Any]:
    print(f"Generating personalized message for {state['company_name']}")
    llm = ChatOllama(model="qwen2.5:7b", temperature=0.7)

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert B2B sales development representative (SDR).
Write a personalized, highly relevant outreach email to the company. Do not use generic openers.
Address their possible pain points and propose the AI automation opportunities identified.
Keep it under 150 words. Focus on value."""),
        ("human", """Company Name: {company_name}
Pain Points Identified: {pain_points}
AI Automation Opportunities: {opportunities}""")
    ])

    chain = prompt | llm

    try:
        response = chain.invoke({
            "company_name": state["company_name"],
            "pain_points": ", ".join(state.get("pain_points", [])),
            "opportunities": ", ".join(state.get("opportunities", []))
        })
        return {"final_message": response.content}
    except Exception as e:
        print(f"Error in personalize node: {e}")
        return {"final_message": f"Error generating message: {e}"}

from langgraph.graph import StateGraph, START, END

def build_local_graph():
    workflow = StateGraph(LeadState)
    workflow.add_node("scrape", scrape_node)
    workflow.add_node("research", research_node)
    workflow.add_node("personalize", personalize_node)

    workflow.add_edge(START, "scrape")
    workflow.add_edge("scrape", "research")
    workflow.add_edge("research", "personalize")
    workflow.add_edge("personalize", END)

    return workflow.compile()
