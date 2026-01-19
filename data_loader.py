"""
Data Loader Module
Loads and cleans trades.csv and holdings.csv
Handles date conversion, normalization, and validation
"""

import pandas as pd
import os
from pathlib import Path
from typing import Tuple, Optional


class DataLoader:
    """Load and preprocess CSV data for the chatbot"""

    def __init__(self, data_dir: str = "."):
        """
        Initialize DataLoader

        Args:
            data_dir: Directory containing CSV files (default: current directory)
        """
        self.data_dir = Path(data_dir)
        self.trades_df = None
        self.holdings_df = None

    def load_data(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Load and clean CSV files

        Returns:
            Tuple of (trades_df, holdings_df)

        Raises:
            FileNotFoundError: If CSV files are not found
            ValueError: If CSV files are invalid
        """
        trades_path = self.data_dir / "trades.csv"
        holdings_path = self.data_dir / "holdings.csv"

        # Verify files exist
        if not trades_path.exists():
            raise FileNotFoundError(f"trades.csv not found at {trades_path}")
        if not holdings_path.exists():
            raise FileNotFoundError(f"holdings.csv not found at {holdings_path}")

        # Load CSV files
        try:
            self.trades_df = pd.read_csv(trades_path)
            self.holdings_df = pd.read_csv(holdings_path)
        except Exception as e:
            raise ValueError(f"Error reading CSV files: {str(e)}")

        # Clean and normalize data
        self._normalize_trades()
        self._normalize_holdings()

        return self.trades_df, self.holdings_df

    def _normalize_trades(self) -> None:
        """Normalize and clean trades dataframe"""
        # Convert column names to lowercase
        self.trades_df.columns = self.trades_df.columns.str.lower()

        # Handle date columns
        date_cols = ["tradedate", "settledate"]
        for col in date_cols:
            if col in self.trades_df.columns:
                # Handle time format (HH:MM.0) and convert to datetime
                self.trades_df[col] = pd.to_datetime(
                    self.trades_df[col], format="%H:%M.%f", errors="coerce"
                )

        # Convert numeric columns
        numeric_cols = [
            "quantity",
            "price",
            "principal",
            "interest",
            "totalcash",
            "allocationqty",
            "allocationprincipal",
            "allocationinterest",
            "allocationfees",
            "allocationcash",
            "tradefxrate",
        ]
        for col in numeric_cols:
            if col in self.trades_df.columns:
                self.trades_df[col] = pd.to_numeric(
                    self.trades_df[col], errors="coerce"
                )

        # Create fund column alias
        if "portfolioname" in self.trades_df.columns:
            self.trades_df["fund"] = self.trades_df["portfolioname"]

        # Create year column from tradedate
        if "tradedate" in self.trades_df.columns:
            self.trades_df["year"] = self.trades_df["tradedate"].dt.year

        # Fill NaN values in name column with empty string
        if "name" in self.trades_df.columns:
            self.trades_df["name"] = self.trades_df["name"].fillna("")

    def _normalize_holdings(self) -> None:
        """Normalize and clean holdings dataframe"""
        # Convert column names to lowercase
        self.holdings_df.columns = self.holdings_df.columns.str.lower()

        # Handle AsOfDate
        if "asofdate" in self.holdings_df.columns:
            # Try parsing date format MM/DD/YY
            self.holdings_df["asofdate"] = pd.to_datetime(
                self.holdings_df["asofdate"], format="%m/%d/%y", errors="coerce"
            )

        # Convert numeric columns
        numeric_cols = [
            "startqty",
            "qty",
            "startprice",
            "price",
            "startfxrate",
            "fxrate",
            "mv_local",
            "mv_base",
            "pl_dtd",
            "pl_qtd",
            "pl_mtd",
            "pl_ytd",
        ]
        for col in numeric_cols:
            if col in self.holdings_df.columns:
                self.holdings_df[col] = pd.to_numeric(
                    self.holdings_df[col], errors="coerce"
                )

        # Create fund column alias
        if "portfolioname" in self.holdings_df.columns:
            self.holdings_df["fund"] = self.holdings_df["portfolioname"]

        # Create year column from asofdate
        if "asofdate" in self.holdings_df.columns:
            self.holdings_df["year"] = self.holdings_df["asofdate"].dt.year

    def get_trades(self) -> pd.DataFrame:
        """Get trades dataframe"""
        if self.trades_df is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        return self.trades_df

    def get_holdings(self) -> pd.DataFrame:
        """Get holdings dataframe"""
        if self.holdings_df is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        return self.holdings_df

    def get_fund_names(self, source: str = "both") -> list:
        """
        Get unique fund names

        Args:
            source: 'trades', 'holdings', or 'both' (default: both)

        Returns:
            List of unique fund names
        """
        funds = set()

        if source in ["trades", "both"]:
            if self.trades_df is not None and "fund" in self.trades_df.columns:
                funds.update(self.trades_df["fund"].dropna().unique())

        if source in ["holdings", "both"]:
            if self.holdings_df is not None and "fund" in self.holdings_df.columns:
                funds.update(self.holdings_df["fund"].dropna().unique())

        return sorted(list(funds))

    def get_available_years(self, source: str = "both") -> list:
        """
        Get available years in data

        Args:
            source: 'trades', 'holdings', or 'both' (default: both)

        Returns:
            Sorted list of years
        """
        years = set()

        if source in ["trades", "both"]:
            if self.trades_df is not None and "year" in self.trades_df.columns:
                years.update(self.trades_df["year"].dropna().unique())

        if source in ["holdings", "both"]:
            if self.holdings_df is not None and "year" in self.holdings_df.columns:
                years.update(self.holdings_df["year"].dropna().unique())

        return sorted([int(y) for y in years if pd.notna(y)])
