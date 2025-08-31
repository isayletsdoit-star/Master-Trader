"""Domain models for the Master Trader app."""
from dataclasses import dataclass


@dataclass
class InstrumentResult:
    """Represents a single instrument search result."""
    trading_symbol: str
    custom_symbol: str
    name: str
    security_id: int
