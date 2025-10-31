from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from config import settings
from llm_service import GeminiLLM
from fastapi.concurrency import run_in_threadpool
from rag_service import ingest_documents, retrieve
from langgraph_agent import run_agent
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

llm = GeminiLLM()

app = FastAPI(
    title="Techtrend Customer Support Agent",
    description="LangGraph-powered AI Support Agent with RAG and HITL",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class IngestRequest(BaseModel):
    documents: List[str]
    metadatas: List[dict] | None = None

class ChatRequest(BaseModel):
    query: str
    user_id: Optional[str] = None

@app.post("/ingest")
async def ingest_data(payload: IngestRequest):
    """
    Endpoint to ingest FAQs or policy documents into Chroma DB.
    """
    try:
        if not payload.documents:
            return {"error": "No documents provided."}
        
        ingest_documents(payload.documents, payload.metadatas)
        return {
            "status": "success",
            "message": f"Ingested {len(payload.documents)} documents successfully."
        }
    
    except Exception as e:
        return {"status": "error", "message": str(e)}
    

@app.post("/chat")
async def chat(payload: ChatRequest):
    query = payload.query
    user_id = payload.user_id

    if not query:
        return {"error": "Query is required"}
    
    try:
        response, session_id = await run_in_threadpool(run_agent, query, user_id)
        return {"query": query, "response": response, "user_id": session_id}
    except Exception as e:
        return {"error": str(e)}

@app.get("/")
async def root():
    return {"message": "Customer Support Agent backend is running!"}

@app.get("/config-check")
async def config_check():
    if not settings.GEMINI_API_KEY:
        return {"status": "error", "message": "Gemini API key not found"}
    return {"status": "ok", "env": settings.ENV}

if __name__ == "__main__":
    if __name__ == "__main__":
        port = int(os.environ.get("PORT", 8000))
        uvicorn.run("main:app", host="0.0.0.0", port=port)

