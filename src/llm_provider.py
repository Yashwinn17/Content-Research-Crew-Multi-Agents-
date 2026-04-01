"""
LLM Provider Factory.
CrewAI v1 expects CrewAI-native LLM instances or model strings.
"""

import os

from crewai import LLM


class LLMProviderFactory:
    """Factory for creating CrewAI-native Gemini and Ollama models."""

    OLLAMA_MODELS = [
        "qwen2.5:7b",
        "llama3.1:8b",
        "mistral:7b",
    ]
    GEMINI_MODEL = "gemini-3.1-flash-lite-preview"

    @classmethod
    def get_ollama(cls, model: str | None = None, temperature: float = 0.3) -> LLM:
        """Return an Ollama LLM instance."""
        model = model or cls.OLLAMA_MODELS[0]
        return LLM(
            model=f"ollama/{model}",
            temperature=temperature,
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        )

    @classmethod
    def get_gemini(cls, temperature: float = 0.3) -> LLM:
        """Return the configured Gemini model."""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise EnvironmentError("GOOGLE_API_KEY not set. Add it to your .env file.")

        return LLM(
            model=f"gemini/{cls.GEMINI_MODEL}",
            api_key=api_key,
            temperature=temperature,
        )

    @classmethod
    def get_llm(cls, prefer: str = "ollama", **kwargs):
        """Return the requested provider, falling back to Ollama if Gemini is unavailable."""
        if prefer == "gemini":
            try:
                return cls.get_gemini(**kwargs)
            except EnvironmentError:
                print("Gemini not configured, falling back to Ollama")
                return cls.get_ollama(**kwargs)
        return cls.get_ollama(**kwargs)
