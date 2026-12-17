import os
from dotenv import load_dotenv

load_dotenv()

# API configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# LLM config (primary: Gemini)
MODEL_NAME = "gemini-3.5-flash-lite"
TEMPERATURE = 0
MAX_RETRIES = 2

# Fallback LLM: NVIDIA NIM
LLM_ENABLE_FALLBACK = os.getenv("LLM_ENABLE_FALLBACK", "true").lower() == "true"
LLM_FALLBACK_PROVIDER = os.getenv("LLM_FALLBACK_PROVIDER", "nvidia")
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
NVIDIA_MODEL = os.getenv("NVIDIA_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b")
LLM_REQUEST_TIMEOUT = int(os.getenv("LLM_REQUEST_TIMEOUT", "60"))
LLM_MAX_RETRIES = int(os.getenv("LLM_MAX_RETRIES", "2"))

# App config
APP_NAME = "Intelligent System diagnostic"
APP_VERSION = "0.1.0"