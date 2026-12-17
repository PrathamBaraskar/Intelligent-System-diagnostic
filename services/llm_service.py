from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from config import (
    GEMINI_API_KEY,
    MODEL_NAME,
    MAX_RETRIES,
    TEMPERATURE,
    LLM_ENABLE_FALLBACK,
    LLM_FALLBACK_PROVIDER,
    NVIDIA_API_KEY,
    NVIDIA_BASE_URL,
    NVIDIA_MODEL,
    LLM_REQUEST_TIMEOUT,
    LLM_MAX_RETRIES,
)


def _get_gemini():
    """Create Gemini LLM instance."""
    if not GEMINI_API_KEY:
        raise ValueError("Gemini API key not detected!")
    return ChatGoogleGenerativeAI(
        model=MODEL_NAME,
        google_api_key=GEMINI_API_KEY,
        temperature=TEMPERATURE,
        max_retries=MAX_RETRIES,
    )


def _get_nvidia():
    """Create NVIDIA NIM LLM instance (OpenAI-compatible)."""
    if not NVIDIA_API_KEY:
        raise ValueError("NVIDIA API key not detected!")
    return ChatOpenAI(
        model=NVIDIA_MODEL,
        api_key=NVIDIA_API_KEY,
        base_url=NVIDIA_BASE_URL,
        temperature=TEMPERATURE,
        max_retries=LLM_MAX_RETRIES,
        timeout=LLM_REQUEST_TIMEOUT,
    )


def get_llm():
    """
    Get LLM instance with fallback support.
    Tries primary (Gemini), falls back to NVIDIA on failure.
    """
    # Try primary: Gemini
    try:
        return _get_gemini()
    except Exception as e:
        if LLM_ENABLE_FALLBACK and LLM_FALLBACK_PROVIDER == "nvidia":
            print(f"[LLM] Primary failed ({e}), falling back to NVIDIA NIM...")
            return _get_nvidia()
        raise