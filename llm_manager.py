"""
LLM Manager Module
Manages Groq LLM API interactions
"""

from typing import Optional
import logging
from config import LLMConfig

logger = logging.getLogger(__name__)


class LLMManager:
    """
    Manages Groq LLM API interactions.

    Features:
    - Uses Groq API for fast, reliable LLM inference
    - No local model downloads required
    - Graceful error handling
    - Simple and lightweight
    """

    def __init__(self, model_name: Optional[str] = None, device: int = -1):
        """
        Initialize LLMManager with Groq.

        Args:
            model_name: Groq model ID (default from config: mixtral-8x7b-32768)
            device: Ignored (kept for compatibility)
        """
        self.model_name = model_name or LLMConfig.MODEL_NAME
        self.api_key = LLMConfig.GROQ_API_KEY
        self.client = None
        self._initialize_groq()

    def _initialize_groq(self) -> None:
        """Initialize the Groq API client"""
        try:
            from groq import Groq

            print(f"Initializing Groq LLM: {self.model_name}")

            if not self.api_key:
                raise ValueError(
                    "GROQ_API_KEY not found. Set it in config.py or as environment variable."
                )

            self.client = Groq(api_key=self.api_key)
            print(f"[+] Groq LLM initialized successfully: {self.model_name}")

        except ImportError as e:
            print(f"[!] Error: Missing Groq dependency - {e}")
            print("Install with: pip install groq")
            self.client = None

        except Exception as e:
            print(f"[!] Error initializing Groq LLM: {e}")
            import traceback

            traceback.print_exc()
            self.client = None

    def is_available(self) -> bool:
        """Check if LLM is available"""
        return self.client is not None

    def generate(self, prompt: str, max_length: int = 512) -> Optional[str]:
        """
        Generate text using Groq LLM.

        Args:
            prompt: Input prompt
            max_length: Maximum output length (not strictly enforced by Groq)

        Returns:
            Generated text or None if LLM unavailable
        """
        if not self.is_available():
            return None

        try:
            message = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model_name,
                temperature=LLMConfig.TEMPERATURE,
                top_p=LLMConfig.TOP_P,
                max_tokens=max_length,
            )

            response = message.choices[0].message.content
            return response.strip() if response else None

        except Exception as e:
            print(f"Error during Groq LLM generation: {e}")
            import traceback

            traceback.print_exc()
            return None

    def get_status(self) -> dict:
        """Get LLM status information"""
        return {
            "model_name": self.model_name,
            "provider": "Groq",
            "available": self.is_available(),
            "status": "[+] Ready"
            if self.is_available()
            else "[!] Failed to initialize",
        }
