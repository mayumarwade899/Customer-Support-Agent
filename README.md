🧠 Techtrend Customer Support AI Agent

An intelligent AI-powered Customer Support Agent built with FastAPI, LangGraph, and Google Gemini LLM, featuring RAG (Retrieval-Augmented Generation) and React + Tailwind frontend.
This project showcases a full-stack implementation where users can upload documents (FAQs, policies, etc.) and chat with an AI agent that retrieves relevant information to respond accurately.

🚀 Features
🔹 Backend (FastAPI + LangGraph + Gemini)

>> Built with FastAPI for speed and scalability
>> Integrates Gemini LLM via a modular GeminiLLM service
>> Implements RAG pipeline:
>> Document ingestion and vector storage using ChromaDB
>> Query-based document retrieval
>> Intelligent context-aware response generation
>> Uses LangGraph Agent for conversational flow management
>> Thread-safe operations via run_in_threadpool
>> Config-driven architecture with .env support

🔹 Frontend (React + Vite + Tailwind)

>> Built with Vite for blazing-fast dev and build times
>> Styled using Tailwind CSS
>> Interactive chat interface for user queries
>> API integration with FastAPI backend
>> Responsive and minimal UI

Purpose: Ingest new documents into ChromaDB
Request body:

{
  "documents": ["Return Policy details...", "Shipping Policy..."],
  "metadatas": [{"source": "policy.pdf"}, {"source": "faq.txt"}]
}

POST /chat

Purpose: Chat with the AI agent
Request body:

{
  "query": "What is the return period?",
  "user_id": "customer_123"
}


Response:
{
  "query": "What is the return period?",
  "response": "The return period is 30 days from delivery.",
  "user_id": "customer_123"
}

🧠 Tech Stack
Backend:
FastAPI
LangGraph
ChromaDB
Google Gemini LLM
Pydantic

Frontend:
React (Vite)
Tailwind CSS

💡 Future Improvements

>> Add persistent user sessions with history tracking
>> Enable multi-document upload via UI
>> Add voice input/output support
>> Integrate authentication for enterprise setup
