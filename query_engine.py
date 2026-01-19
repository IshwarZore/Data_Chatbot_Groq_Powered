"""
Query Engine Module - Version 2 (LangChain)
Uses LangChain + HuggingFace to generate pandas queries
Includes fallback to v1 rule-based queries
"""

import pandas as pd
from typing import Any, Optional
from prompt_manager import PromptManager
from llm_manager import LLMManager


class QueryEngine:
    """
    Execute queries on CSV data using LLM-generated pandas code with LangChain.

    Flow:
    1. Initialize LangChain LLM manager
    2. Try LLM to generate pandas expression
    3. Execute expression safely
    4. Format the answer with LLM (or simple formatting)
    5. Fall back to v1 rule-based parser when LLM fails
    """

    def __init__(self, trades_df: pd.DataFrame, holdings_df: pd.DataFrame):
        self.trades_df = trades_df
        self.holdings_df = holdings_df
        self.trades_schema = self._get_schema_description(trades_df, "trades")
        self.holdings_schema = self._get_schema_description(holdings_df, "holdings")
        self.prompt_manager = PromptManager("prompts.txt")

        # Prepare fallback flags
        self.fallback_parser = None
        self.fallback_available = False

        # Initialize LLM manager (using Groq API)
        print("Initializing Groq LLM Manager...")
        self.llm_manager = LLMManager(
            model_name=None, device=-1
        )  # Uses config defaults
        self.use_llm = bool(self.llm_manager and self.llm_manager.is_available())

        # Initialize v1 fallback regardless (used when LLM fails)
        self._init_v1_fallback()

    def _init_v1_fallback(self) -> None:
        try:
            from intent_parser import IntentParser

            self.fallback_parser = IntentParser(model_name="", device=-1)
            self.fallback_available = True
            print("[+] V1 fallback initialized")
        except Exception as e:
            print(f"[!] V1 fallback initialization failed: {e}")
            print(
                "[!] This is expected if torch is not fully configured. Using LLM-only mode."
            )
            self.fallback_available = False

    @staticmethod
    def _get_schema_description(df: pd.DataFrame, name: str) -> str:
        cols = [f"{col}({df[col].dtype})" for col in df.columns]
        return f"{name}: {df.shape[0]} rows, {df.shape[1]} cols: {', '.join(cols)}"

    def execute(self, question: str) -> str:
        try:
            print("\n=== QUERY ENGINE (v2) ===")
            print(f"Question: {question}")

            # Try LLM path
            if self.use_llm and self.llm_manager.is_available():
                print("Attempting LLM-based approach...")
                answer = self._execute_llm_approach(question)
                if answer:
                    return answer
                print("LLM approach failed, trying fallback...")

            # Fallback to v1
            if self.fallback_available:
                print("Using v1 rule-based fallback...")
                answer = self._execute_v1_fallback(question)
                if answer:
                    return answer

            return "Sorry can not find the answer"

        except Exception as e:
            print(f"Query execution error: {e}")
            return "Sorry can not find the answer"

    def _execute_llm_approach(self, question: str) -> Optional[str]:
        try:
            code = self._generate_query_code(question)
            if not code:
                return None

            result = self._execute_query_code(code)
            if result is None or (isinstance(result, pd.DataFrame) and result.empty):
                return None

            answer = self._format_answer(question, result)
            return answer

        except Exception as e:
            print(f"LLM approach error: {e}")
            return None

    def _execute_v1_fallback(self, question: str) -> Optional[str]:
        try:
            trades_funds = set(self.trades_df["fund"].unique().tolist())
            holdings_funds = set(self.holdings_df["fund"].unique().tolist())
            available_funds = list(trades_funds | holdings_funds)
            available_years = sorted(self.holdings_df["year"].unique().tolist())

            intent_result = self.fallback_parser.parse(
                question, available_funds, available_years
            )
            from intent_parser import QueryIntent

            intent = intent_result.get("intent")

            if intent == QueryIntent.TOTAL_TRADES:
                fund = intent_result.get("fund")
                if fund:
                    trades = self.trades_df[self.trades_df["fund"] == fund]
                    if not trades.empty:
                        return (
                            f"The total number of trades for {fund} is {len(trades)}."
                        )

            if intent == QueryIntent.TOTAL_HOLDINGS:
                fund = intent_result.get("fund")
                if fund:
                    holdings = self.holdings_df[self.holdings_df["fund"] == fund]
                    if not holdings.empty:
                        return f"The total number of holdings for {fund} is {len(holdings)}."

            if intent == QueryIntent.YEARLY_PNL:
                fund = intent_result.get("fund")
                year = intent_result.get("year")
                if fund:
                    holdings = self.holdings_df[self.holdings_df["fund"] == fund]
                    if year:
                        holdings = holdings[holdings["year"] == year]
                    if not holdings.empty:
                        pnl = holdings["pl_ytd"].sum()
                        if year:
                            return f"The P&L for {fund} in {year} is ${pnl:,.2f}."
                        else:
                            return f"The total P&L for {fund} is ${pnl:,.2f}."

            if intent == QueryIntent.TOP_FUND:
                year = intent_result.get("year")
                holdings = self.holdings_df.copy()
                if year:
                    holdings = holdings[holdings["year"] == year]
                if not holdings.empty:
                    fund_pnl = holdings.groupby("fund")["pl_ytd"].sum()
                    if not fund_pnl.empty:
                        top_fund = fund_pnl.idxmax()
                        top_pnl = fund_pnl.max()
                        if year:
                            return f"The top performing fund in {year} is {top_fund} with P&L of ${top_pnl:,.2f}."
                        else:
                            return f"The top performing fund is {top_fund} with P&L of ${top_pnl:,.2f}."

            if intent == QueryIntent.WORST_FUND:
                year = intent_result.get("year")
                holdings = self.holdings_df.copy()
                if year:
                    holdings = holdings[holdings["year"] == year]
                if not holdings.empty:
                    fund_pnl = holdings.groupby("fund")["pl_ytd"].sum()
                    if not fund_pnl.empty:
                        worst_fund = fund_pnl.idxmin()
                        worst_pnl = fund_pnl.min()
                        if year:
                            return f"The worst performing fund in {year} is {worst_fund} with P&L of ${worst_pnl:,.2f}."
                        else:
                            return f"The worst performing fund is {worst_fund} with P&L of ${worst_pnl:,.2f}."

            return None

        except Exception as e:
            print(f"V1 fallback error: {e}")
            return None

    def _generate_query_code(self, question: str) -> Optional[str]:
        try:
            prompt = self.prompt_manager.format_prompt(
                "CODE_GENERATION",
                trades_schema=self.trades_schema,
                holdings_schema=self.holdings_schema,
                question=question,
            )

            if not prompt:
                print("Could not load CODE_GENERATION prompt")
                return None

            print(f"Sending prompt to LLM (length: {len(prompt)})")
            response = self.llm_manager.generate(prompt, max_length=512)
            if not response:
                print("LLM returned empty response")
                return None

            code = response.replace("```python", "").replace("```", "").strip()
            return code

        except Exception as e:
            print(f"Code generation error: {e}")
            return None

    def _execute_query_code(self, code: str) -> Any:
        try:
            print(f"Executing code: {code}")
            namespace = {
                "trades_df": self.trades_df,
                "holdings_df": self.holdings_df,
                "pd": pd,
            }
            result = eval(code, {"__builtins__": {}}, namespace)
            return result
        except Exception as e:
            print(f"Code execution error: {e}")
            return None

    def _format_answer(self, question: str, result: Any) -> Optional[str]:
        try:
            if isinstance(result, pd.DataFrame):
                result_str = result.to_string(index=False)
            elif isinstance(result, pd.Series):
                result_str = result.to_string()
            else:
                result_str = str(result)

            prompt = self.prompt_manager.format_prompt(
                "ANSWER_FORMATTING", question=question, result_str=result_str
            )
            if not prompt:
                return f"Result: {result_str}"

            response = self.llm_manager.generate(prompt, max_length=512)
            if response:
                return response
            return f"Result: {result_str}"

        except Exception as e:
            print(f"Answer formatting error: {e}")
            return str(result)
