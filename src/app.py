from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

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

# Hello World endpoint
@app.get("/")
async def hello_world():
    """Simple hello world endpoint"""
    return {"message": "Hello World!"}

@app.post("/query")
async def process_query(query: dict):
    return {
        "status": "success",
        "query": query,
        "message": "Query processing endpoint - implement your logic here"
    }

# Run the application
if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
