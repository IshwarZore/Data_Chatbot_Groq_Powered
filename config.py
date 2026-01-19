"""
Configuration Module
Centralized settings for the chatbot application
"""

from enum import Enum
from typing import Optional
import os

# ==============================================================================
# UTILITY FUNCTIONS
# ==============================================================================


def load_groq_api_key():
    """Load Groq API key from GroqAPI.txt file or environment variable"""
    # Try to load from GroqAPI.txt first
    try:
        with open("GroqAPI.txt", "r") as f:
            for line in f:
                if line.startswith("Key :"):
                    api_key = line.split(":", 1)[1].strip()
                    if api_key:
                        return api_key
    except FileNotFoundError:
        pass
    except Exception as e:
        print(f"Warning: Could not read GroqAPI.txt: {e}")

    # Fallback to environment variable
    return os.getenv("GROQ_API_KEY", "")


# ==============================================================================
# LLM CONFIGURATION (GROQ)
# ==============================================================================


class LLMConfig:
    """Language Model Configuration for Groq API"""

    # Groq API Key (load from GroqAPI.txt or environment variable)
    GROQ_API_KEY = load_groq_api_key()

    # Model selection - Groq available models (as of Jan 2026):
    # - "llama-3.3-70b-versatile" (CURRENT - recommended for reasoning)
    # - "llama-3.1-8b-instant" (faster, lightweight)
    # - "openai/gpt-oss-120b" (very capable but slower)
    # - "openai/gpt-oss-20b" (good balance)
    MODEL_NAME = "llama-3.3-70b-versatile"

    # Model generation parameters
    MAX_LENGTH = 512
    TEMPERATURE = 0  # Deterministic output for consistency
    TOP_P = 1


# ==============================================================================
# DATA CONFIGURATION
# ==============================================================================


class DataConfig:
    """Data Loading Configuration"""

    # CSV file paths (relative to project root)
    TRADES_FILE = "trades.csv"
    HOLDINGS_FILE = "holdings.csv"

    # Column mappings (original → normalized)
    TRADES_COLUMNS_MAP = {
        "PortfolioName": "fund",
        "TradeDate": "tradedate",
        "SettleDate": "settledate",
    }

    HOLDINGS_COLUMNS_MAP = {
        "PortfolioName": "fund",
        "AsOfDate": "asofdate",
    }

    # Date parsing formats
    TRADES_DATE_FORMAT = "%H:%M.%f"  # HH:MM.0 format
    HOLDINGS_DATE_FORMAT = "%m/%d/%y"  # MM/DD/YY format


# ==============================================================================
# QUERY CONFIGURATION
# ==============================================================================


class QueryConfig:
    """Query Engine Configuration"""

    # P&L columns to use (in order of preference)
    PNL_COLUMNS = ["pl_ytd", "pl_mtd", "pl_dtd"]

    # Performance calculation method
    # Options: "sum", "mean", "weighted"
    PERFORMANCE_METRIC = "sum"

    # Minimum data points for valid query
    MIN_VALID_RECORDS = 1

    # Number formatting
    CURRENCY_FORMAT = "${:,.2f}"
    PERCENTAGE_FORMAT = "{:.2f}%"


# ==============================================================================
# UI CONFIGURATION
# ==============================================================================


class UIConfig:
    """Streamlit UI Configuration"""

    # Page configuration
    PAGE_TITLE = "PropertyLoop Data Chatbot"
    PAGE_ICON = "💬"
    LAYOUT = "wide"

    # Chat configuration
    MAX_MESSAGE_LENGTH = 10000
    DEFAULT_PLACEHOLDER = "e.g., How many trades does HoldCo 1 have?"

    # Styling
    USER_MESSAGE_BG = "#e3f2fd"  # Light blue
    BOT_MESSAGE_BG = "#f5f5f5"  # Light gray

    # Sidebar info
    SHOW_DATA_SUMMARY = True
    SHOW_AVAILABLE_FUNDS = True


# ==============================================================================
# CHATBOT BEHAVIOR
# ==============================================================================


class ChatbotConfig:
    """Chatbot Behavior Configuration"""

    # Refusal message (MUST be exact as per requirements)
    REFUSAL_MESSAGE = "Sorry can not find the answer"

    # Empty question handling
    EMPTY_QUESTION_RESPONSE = "Please ask a question about the trades or holdings data."

    # Loading message
    LOADING_MESSAGE = "Processing your question..."

    # Error handling
    LOG_ERRORS = True
    SHOW_ERRORS_TO_USER = False  # Don't expose internal errors


# ==============================================================================
# SUPPORTED QUESTION TYPES
# ==============================================================================


class SupportedQuestions(Enum):
    """Documentation of supported question types"""

    TOTAL_TRADES = "Total number of trades for a fund"
    TOTAL_HOLDINGS = "Total number of holdings for a fund"
    YEARLY_PNL = "Yearly profit & loss for a fund"
    COMPARE_FUNDS = "Compare funds by yearly performance"
    TOP_FUND = "Top performing fund for a year"
    WORST_FUND = "Worst performing fund for a year"


# ==============================================================================
# VALIDATION RULES
# ==============================================================================


class ValidationRules:
    """Data Validation Rules"""

    # Required columns in trades.csv
    REQUIRED_TRADES_COLUMNS = [
        "portfolioname",  # Normalized to 'fund'
        "tradedate",
        "quantity",
        "price",
    ]

    # Required columns in holdings.csv
    REQUIRED_HOLDINGS_COLUMNS = [
        "portfolioname",  # Normalized to 'fund'
        "asofdate",
        "qty",
    ]

    # Numeric columns (must be convertible)
    NUMERIC_COLUMNS = [
        "quantity",
        "qty",
        "price",
        "principal",
        "interest",
        "totalcash",
        "mv_local",
        "mv_base",
        "pl_dtd",
        "pl_qtd",
        "pl_mtd",
        "pl_ytd",
    ]


# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================


def get_config(section: str) -> dict:
    """Get configuration section as dict"""

    configs = {
        "llm": {k: v for k, v in vars(LLMConfig).items() if not k.startswith("_")},
        "data": {k: v for k, v in vars(DataConfig).items() if not k.startswith("_")},
        "query": {k: v for k, v in vars(QueryConfig).items() if not k.startswith("_")},
        "ui": {k: v for k, v in vars(UIConfig).items() if not k.startswith("_")},
        "chatbot": {
            k: v for k, v in vars(ChatbotConfig).items() if not k.startswith("_")
        },
    }

    return configs.get(section, {})


def print_config():
    """Print all configuration values"""

    print("\n" + "=" * 70)
    print("CHATBOT CONFIGURATION")
    print("=" * 70)

    print("\n[LLM CONFIG]")
    for key, value in vars(LLMConfig).items():
        if not key.startswith("_"):
            print(f"  {key}: {value}")

    print("\n[DATA CONFIG]")
    for key, value in vars(DataConfig).items():
        if not key.startswith("_"):
            print(f"  {key}: {value}")

    print("\n[QUERY CONFIG]")
    for key, value in vars(QueryConfig).items():
        if not key.startswith("_"):
            print(f"  {key}: {value}")

    print("\n[UI CONFIG]")
    for key, value in vars(UIConfig).items():
        if not key.startswith("_"):
            print(f"  {key}: {value}")

    print("\n[CHATBOT CONFIG]")
    for key, value in vars(ChatbotConfig).items():
        if not key.startswith("_"):
            print(f"  {key}: {value}")

    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    # Test configuration
    print_config()
