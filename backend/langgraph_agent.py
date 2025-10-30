import os
import re
import sqlite3
from datetime import datetime
import uuid
from google import genai
from langgraph.graph import StateGraph, START, END # type: ignore
from typing import TypedDict, List
from rag_service import retrieve
from dotenv import load_dotenv
load_dotenv()

DB_PATH = "user_memory.db"
MAX_MESSAGES = 5
GREETINGS = {
    "hi", "hello", "hey", "good morning", "good afternoon", "good evening"
}
ESCALATION_KEYWORDS = {"refund", "cancel", "escalate", "complaint", "agent", "representative", "human"}

class ChatState(TypedDict):
    query: str
    context: str
    answer: str
    confidence: float
    messages: List[str]
    escalate: bool
    user_id: str


client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT UNIQUE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            query TEXT,
            answer TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def create_user(user_id: str | None = None) -> str:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    if user_id:
        cursor.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        if row:
            conn.close()
            return user_id
        
    new_user_id = f"user_{uuid.uuid4().hex[:8]}"
    cursor.execute("INSERT INTO users (user_id) VALUES (?)", [new_user_id])
    conn.commit()
    conn.close()
    print(f"🆕 New user created in DB: {new_user_id}")
    return new_user_id

def save_user_history(user_id: str, query: str, answer: str):
    """Save chat history into SQLite DB."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO user_history (user_id, query, answer, timestamp) VALUES (?, ?, ?, ?)",
        (user_id, query, answer, datetime.now()),
    )
    conn.commit()
    conn.close()


def lookup_user_history(user_id: str, limit: int = 3) -> str:
    """Retrieve the last few interactions for a user."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT query, answer FROM user_history WHERE user_id = ? ORDER BY id DESC LIMIT ?",
        (user_id, limit),
    )
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return ""

    history_text = "\n".join(
        [f"User asked: {q}\nAI answered: {a}" for q, a in rows]
    )
    return f"Recent history:\n{history_text}"


init_db()

def normalize_text(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())

def is_greeting(msg: str) -> bool:
    t = normalize_text(msg)
    return any(t.startswith(greet) or greet in t for greet in GREETINGS)

def trim_messages(messages: List[str], max_messages: int = MAX_MESSAGES) -> List[str]:
    return messages[-max_messages:] if messages else []

def detect_escalation(state: ChatState) -> ChatState:
    query = state["query"].lower()
    escalate = any(keyword in query for keyword in ESCALATION_KEYWORDS)
    if escalate:
        print("🚨 Escalation detected for query:", state["query"])
    return {**state, "escalate": escalate}


def retrieve_context(state: ChatState) -> ChatState:
    query = state["query"]
    if is_greeting(query):
        # No need to retrieve context for greetings
        print("🙋 Greeting detected — skipping RAG retrieval.")
        return {**state, "context": "", "confidence": 1.0}

    print("🔍 Retrieving relevant context for:", query)
    docs = retrieve(query, top_k=5)
    user_history = lookup_user_history(state["user_id"])
    combined_context = "\n".join(docs) + ("\n\n" + user_history if user_history else "")
    return {**state, "context": combined_context, "confidence": 0.85 if combined_context else 0.0}


def generate_answer(state: ChatState) -> ChatState:
    print("🧠 Generating response using Gemini...")
    query = state["query"]
    messages = state.get("messages", [])
    user_id = state["user_id"]

    if is_greeting(query):
        greeting_responses = [
            "Hello! 👋 How can I assist you today?",
            "Hey there! 😊 What can I help you with?",
            "Hi! 👋 I'm here to answer your questions about TechTrend.",
            "Good to see you! How can I help you today?",
            "Thanks for reaching out! What do you need help with?"
        ]
        answer = greeting_responses[hash(query) % len(greeting_responses)]
        save_user_history(user_id, query, answer)
        return {**state, "answer": answer, "messages": trim_messages(messages + [f"AGENT: {answer}"])}

    if state.get("escalate"):
        fallback_msg = (
            "I've forwarded your request to our support team. "
            "You can also call **1-800-555-0199** or type 'agent' to speak with a live representative."
        )
        save_user_history(user_id, query, answer)
        return {**state, "answer": answer, "messages": trim_messages(messages + [f"AGENT: {answer}"])}

    if not state["context"] or state["confidence"] < 0.6:
        answer = (
            "I'm sorry, I don't have enough information to answer that right now."
            "Please call our toll-free support number **1-800-555-0199** or type 'agent'"
            "to connect with a live support representative."
        )
        
        save_user_history(user_id, query, answer)
        return {**state, "answer": answer, "messages": trim_messages(messages + [f"AGENT: {answer}"])}

    prompt = f"""
    You are a helpful and professional customer support AI for **TechTrend**.

    Use ONLY the provided context below to answer the user's question as accurately and clearly as possible.  
    If the context partially answers the question, infer the most likely answer logically — but **never invent new information** beyond what is given.  
    If no relevant information is available, respond politely with the fallback message:
    "I'm sorry, I don’t have enough information to answer that right now. 
    Please call our toll-free support number 1-800-555-0199 or type 'agent' to connect with a live support representative."

    Context:
    {state["context"]}

    Question:
    {query}
    """
    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    answer_text = getattr(response, "text", None) or "Sorry, something went wrong."
    save_user_history(user_id, query, answer_text)
    return {**state, "answer": answer_text, "messages": trim_messages(messages + [f"AGENT: {answer_text}"])}


workflow = StateGraph(ChatState)
workflow.add_node("detect_escalation", detect_escalation)
workflow.add_node("retrieve", retrieve_context)
workflow.add_node("generate", generate_answer)

workflow.add_edge(START, "detect_escalation")
workflow.add_edge("detect_escalation", "retrieve")
workflow.add_edge("retrieve", "generate")
workflow.add_edge("generate", END)
graph = workflow.compile()

def run_agent(query: str, user_id: str | None = None, initial_messages: List[str] | None = None):
    """Run the AI agent with dynamic user handling."""
    user_id = create_user(user_id)

    initial_state = {
        "query": query,
        "context": "",
        "answer": "",
        "confidence": 0.0,
        "messages": initial_messages or [],
        "escalate": False,
        "user_id": user_id,
    }

    final_state = graph.invoke(initial_state)
    return final_state["answer"], user_id

if __name__ == "__main__":
    print("💬 Testing greeting:")
    answer, uid = run_agent("hello")
    print(f"Answer: {answer}\n")

    print("💬 Testing policy question:")
    answer, _ = run_agent("Can I return a product after 30 days?", user_id=uid)
    print(f"Answer: {answer}")
