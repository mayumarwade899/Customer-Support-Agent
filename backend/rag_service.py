import os
from typing import List
from chromadb import PersistentClient
from sentence_transformers import SentenceTransformer
import torch

# Initialize Chroma client
chroma_client = PersistentClient(path="./chroma_db")

def get_collection(name="customer_support"):
    try:
        return chroma_client.get_collection(name)
    except:
        return chroma_client.create_collection(name)

collection = get_collection()

# ✅ Define embedding model before usage
EMBEDDING_MODEL_NAME = "all-mpnet-base-v2"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME, device=DEVICE)

def embed_texts(texts: List[str], is_query: bool = False) -> List[List[float]]:
    """
    Generate embeddings for a list of texts.
    Adds BGE/E5-style prefixes to improve retrieval quality.
    """
    prefix = "query: " if is_query else "passage: "
    processed_texts = [prefix + t for t in texts]
    embeddings = embedding_model.encode(
        processed_texts, 
        show_progress_bar=False, 
        normalize_embeddings=True
    )
    return embeddings.tolist()

def ingest_documents(documents: List[str], metadatas: List[dict] = None):
    """
    Ingest documents into Chroma DB.
    Each document can have optional metadata like user_id, thread_id, timestamp
    """
    embeddings = embed_texts(documents, is_query=False)
    ids = [str(i) for i in range(len(documents))]

    if not metadatas:
        metadatas = [{"source": "manual_ingest"} for _ in documents]

    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )
    print(f"✅ Ingested {len(documents)} documents into Chroma DB using {EMBEDDING_MODEL_NAME}.")

def retrieve(query: str, top_k: int = 5) -> List[str]:
    """
    Retrieve top_k relevant documents for a query
    """
    query_embedding = embed_texts([query], is_query=True)[0]
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    docs = results.get('documents', [[]])[0]
    metadatas = results.get('metadatas', [[]])[0]

    if not docs:
        print("⚠️ No relevant documents found.")
        return []

    print(f"✅ Retrieved {len(docs)} documents for query: '{query}'")
    return docs
