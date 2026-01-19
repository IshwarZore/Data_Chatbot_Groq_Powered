"""
Intent Parser Module
Uses local LLM to parse user questions and extract intent/parameters
"""

import re
from typing import Dict, Optional, List
from enum import Enum


class QueryIntent(Enum):
    """Supported query intents"""

    TOTAL_TRADES = "total_trades"
    TOTAL_HOLDINGS = "total_holdings"
    YEARLY_PNL = "yearly_pnl"
    COMPARE_FUNDS = "compare_funds"
    TOP_FUND = "top_fund"
    WORST_FUND = "worst_fund"
    UNSUPPORTED = "unsupported"


class IntentParser:
    """Parse user questions using a lightweight, rule-based parser with optional local LLM.

    Heavy libraries (`transformers`, `torch`) are imported lazily inside the class
    so that importing this module does not trigger Streamlit's file watcher issues.
    """

    def __init__(self, model_name: str = "google/flan-t5-large", device: int = -1):
        """Initialize IntentParser.

        Args:
            model_name: Hugging Face model ID (used if available)
            device: -1 for CPU, 0+ for GPU
        """
        self.model_name = model_name
        self.device = device
        self.pipeline = None

        # Try to initialize the HF pipeline lazily. Failure is non-fatal;
        # the parser will fall back to rule-based parsing.
        try:
            from transformers import pipeline as hf_pipeline  # type: ignore

            self.pipeline = hf_pipeline(
                "text2text-generation",
                model=model_name,
                device=device,
                do_sample=False,
                max_length=512,
            )
        except Exception:
            # Keep pipeline as None; rule-based parsing will still work.
            self.pipeline = None

    def parse(
        self, question: str, available_funds: List[str], available_years: List[int]
    ) -> Dict:
        """Parse a natural language question and return intent + parameters.

        Returns a dict with keys: intent (QueryIntent), fund (optional), year (optional), metric (optional).
        """
        result = {
            "intent": QueryIntent.UNSUPPORTED,
            "fund": None,
            "year": None,
            "metric": None,
            "confidence": 0.0,
        }

        if not question or not question.strip():
            return result

        q = question.lower()

        # Rule-based intent detection (reliable and deterministic)
        if self._is_total_trades_query(q):
            result["intent"] = QueryIntent.TOTAL_TRADES
            result["fund"] = self._extract_fund(q, available_funds)

        elif self._is_total_holdings_query(q):
            result["intent"] = QueryIntent.TOTAL_HOLDINGS
            result["fund"] = self._extract_fund(q, available_funds)

        elif self._is_yearly_pnl_query(q):
            result["intent"] = QueryIntent.YEARLY_PNL
            result["fund"] = self._extract_fund(q, available_funds)
            result["year"] = self._extract_year(q, available_years)

        elif self._is_compare_funds_query(q):
            result["intent"] = QueryIntent.COMPARE_FUNDS
            result["year"] = self._extract_year(q, available_years)

        elif self._is_top_fund_query(q):
            result["intent"] = QueryIntent.TOP_FUND
            result["year"] = self._extract_year(q, available_years)
            result["metric"] = "performance"

        elif self._is_worst_fund_query(q):
            result["intent"] = QueryIntent.WORST_FUND
            result["year"] = self._extract_year(q, available_years)
            result["metric"] = "performance"

        return result

    # --------- Intent detection helpers (rule-based) ----------
    @staticmethod
    def _is_total_trades_query(question: str) -> bool:
        keywords = [
            "total trades",
            "how many trades",
            "number of trades",
            "trade count",
        ]
        return any(kw in question for kw in keywords)

    @staticmethod
    def _is_total_holdings_query(question: str) -> bool:
        keywords = [
            "total holdings",
            "how many holdings",
            "number of holdings",
            "holding count",
            "holdings count",
        ]
        return any(kw in question for kw in keywords)

    @staticmethod
    def _is_yearly_pnl_query(question: str) -> bool:
        # require at least two keywords to reduce false positives
        keywords = [
            "pnl",
            "profit",
            "loss",
            "p&l",
            "earnings",
            "returns",
            "yearly",
            "year",
            "ytd",
            "performance",
            "gain",
        ]
        count = sum(1 for kw in keywords if kw in question)
        return count >= 2

    @staticmethod
    def _is_compare_funds_query(question: str) -> bool:
        keywords = [
            "compare",
            " vs ",
            " versus ",
            "versus",
            "between",
            "which is better",
            "compare funds",
        ]
        return any(kw in question for kw in keywords)

    @staticmethod
    def _is_top_fund_query(question: str) -> bool:
        keywords = [
            "top fund",
            "best fund",
            "best performing",
            "highest return",
            "top performing",
        ]
        return any(kw in question for kw in keywords)

    @staticmethod
    def _is_worst_fund_query(question: str) -> bool:
        keywords = [
            "worst fund",
            "worst performing",
            "lowest return",
            "worst performance",
            "lowest performance",
        ]
        return any(kw in question for kw in keywords)

    # --------- Parameter extraction helpers ----------
    @staticmethod
    def _extract_fund(question: str, available_funds: List[str]) -> Optional[str]:
        for fund in available_funds:
            if fund and fund.lower() in question:
                return fund
        return None

    @staticmethod
    def _extract_year(question: str, available_years: List[int]) -> Optional[int]:
        # Find 4-digit year tokens and match against available_years
        full_years = re.findall(r"\b\d{4}\b", question)
        for ys in full_years:
            try:
                y = int(ys)
                if y in available_years:
                    return y
            except Exception:
                continue
        return None
