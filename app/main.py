"""Entry point for the Master Trader application."""
from __future__ import annotations

import logging

from app.services.csv_repo import CsvRepository
from app.ui import create_main_window, run
from app.utils.config import load_config, save_config
from app.utils.logging_setup import setup_logging


def main() -> None:
    """Run the application."""
    setup_logging()
    logging.getLogger(__name__).info("Starting Master Trader")
    config = load_config()
    repo = CsvRepository()
    window = create_main_window(config)
    try:
        run(window, repo, config)
    finally:
        save_config(config)


if __name__ == "__main__":  # pragma: no cover
    main()
