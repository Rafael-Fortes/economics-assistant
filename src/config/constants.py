import os

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_API_URL = os.getenv("GROQ_API_URL")

MODEL_NAME = os.getenv("MODEL_NAME", "meta-llama/llama-4-scout-17b-16e-instruct")

ECONOMICS_ASSISTANT_MANAGER_BASE_URL = os.getenv("ECONOMICS_ASSISTANT_MANAGER_BASE_URL", "http://localhost:8000")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is not set")

if not GROQ_API_URL:
    raise ValueError("GROQ_API_URL is not set")

if not MODEL_NAME:
    raise ValueError("MODEL_NAME is not set")