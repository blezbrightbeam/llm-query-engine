from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import asyncio
from typing import Optional

from research_crew import ResearchCrew

# Create FastAPI app instance
app = FastAPI(
    title="LLM Query Engine API",
    description="A REST API for LLM query processing",
    version="1.0.0"
)

# Add CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this based on your needs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class ResearchRequest(BaseModel):
    topic: str
    analysis_type: Optional[str] = "comprehensive"

class ResearchResponse(BaseModel):
    status: str
    topic: str
    result: Optional[str] = None
    error: Optional[str] = None

# Hello World endpoint
@app.get("/")
async def hello_world():
    """Simple hello world endpoint"""
    return {"message": "Hello World! LLM Query Engine API with Research Crew"}

@app.post("/research", response_model=ResearchResponse)
async def conduct_research(request: ResearchRequest):
    """
    Conduct research using the CrewAI research team
    """
    try:
        # Initialize the research crew
        research_crew = ResearchCrew()
        
        # Prepare inputs for the crew
        inputs = {
            "topic": request.topic
        }
        
        # Run the crew (this might take a while)
        result = await asyncio.get_event_loop().run_in_executor(
            None, research_crew.kickoff, inputs
        )
        
        return ResearchResponse(
            status="success",
            topic=request.topic,
            result=str(result)
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Research failed: {str(e)}"
        )

@app.post("/query")
async def process_query(query: dict):
    """Legacy query endpoint - redirects to research"""
    return {
        "status": "success",
        "query": query,
        "message": "Use the /research endpoint for AI-powered research",
        "redirect": "/research"
    }

# Run the application
if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
