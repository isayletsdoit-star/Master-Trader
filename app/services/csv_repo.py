"""CSV repository providing search over instrument data."""
from __future__ import annotations

import difflib
import logging
from datetime import datetime
from pathlib import Path
from typing import List

import pandas as pd

from app.domain.models import InstrumentResult

REQUIRED_COLUMNS = [
    "SEM_SMST_SECURITY_ID",
    "SEM_TRADING_SYMBOL",
    "SEM_CUSTOM_SYMBOL",
    "SM_SYMBOL_NAME",
]


class CsvRepository:
    """Repository that loads and searches instrument CSV data."""

    def __init__(self) -> None:
        self._df: pd.DataFrame | None = None
        self._last_loaded: datetime | None = None
        self._logger = logging.getLogger(self.__class__.__name__)

    def load_csv(self, path: str | Path) -> None:
        """Load and cache the CSV at *path*."""
        csv_path = Path(path)
        if not csv_path.exists():
            raise FileNotFoundError(csv_path)
        df = pd.read_csv(csv_path)
        missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing:
            raise ValueError(f"Missing columns: {missing}")
        self._df = df
        self._last_loaded = datetime.utcnow()
        self._logger.info("Loaded CSV %s with %s rows", csv_path, len(df))

    def is_loaded(self) -> bool:
        return self._df is not None

    def get_summary(self) -> dict:
        return {
            "row_count": int(len(self._df)) if self._df is not None else 0,
            "last_loaded": self._last_loaded,
        }

    def search(self, query: str, limit: int = 200) -> List[InstrumentResult]:
        """Search the cached CSV for *query* across symbol fields."""
        if not self._df is not None:
            return []
        if not query:
            return []
        q = query.strip().lower()
        df = self._df.copy()
        # exact matches
        exact_mask = (
            df["SEM_TRADING_SYMBOL"].str.lower() == q
        ) | (
            df["SEM_CUSTOM_SYMBOL"].str.lower() == q
        ) | (
            df["SM_SYMBOL_NAME"].str.lower() == q
        )
        exact_df = df[exact_mask]
        # contains matches
        contains_mask = (
            df["SEM_TRADING_SYMBOL"].str.lower().str.contains(q, na=False)
            | df["SEM_CUSTOM_SYMBOL"].str.lower().str.contains(q, na=False)
            | df["SM_SYMBOL_NAME"].str.lower().str.contains(q, na=False)
        ) & ~exact_mask
        contains_df = df[contains_mask]
        # fuzzy matches
        remaining_df = df[~(exact_mask | contains_mask)]
        fuzzy_rows = []
        for _, row in remaining_df.iterrows():
            fields = [
                str(row["SEM_TRADING_SYMBOL"]),
                str(row["SEM_CUSTOM_SYMBOL"]),
                str(row["SM_SYMBOL_NAME"]),
            ]
            if any(
                difflib.SequenceMatcher(None, q, f.lower()).ratio() > 0.7 for f in fields
            ):
                fuzzy_rows.append(row)
        fuzzy_df = pd.DataFrame(fuzzy_rows)
        result_df = pd.concat([exact_df, contains_df, fuzzy_df]).head(limit)
        self._logger.info("Search term='%s' results=%s", query, len(result_df))
        results: List[InstrumentResult] = []
        for _, r in result_df.iterrows():
            results.append(
                InstrumentResult(
                    trading_symbol=str(r["SEM_TRADING_SYMBOL"]),
                    custom_symbol=str(r["SEM_CUSTOM_SYMBOL"]),
                    name=str(r["SM_SYMBOL_NAME"]),
                    security_id=int(r["SEM_SMST_SECURITY_ID"]),
                )
            )
        return results
