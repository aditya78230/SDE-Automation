import os
from dotenv import load_env
from langchain_qroq import ChatGroq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = "qwen/qwen3.8-27b"

CHROMA_PERSIST_DIRECTORY = os.getenv(
    "CHROMA_PERSIST_DIRECTORY",
    "./chroma_db"
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)

def get_llm():
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is missing from environment variables")
    return ChatGroq(
        model = GROQ_MODEL,
        api_key = GROQ_API_KEY,
        temperature = 0.6,
        mox_tokens=1024
    )