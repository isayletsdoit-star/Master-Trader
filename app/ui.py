"""User interface for the Master Trader app."""
from __future__ import annotations

import logging
from typing import Dict, List

import PySimpleGUI as sg

from app.domain.models import InstrumentResult
from app.services.csv_repo import CsvRepository
from app.utils.config import CONFIG_PATH

STRINGS: Dict[str, str] = {
    "app_title": "Master Trader",
    "choose_csv": "Choose CSV",
    "refresh_csv": "Refresh CSV",
    "search": "Search",
    "clear": "Clear",
    "copy_id": "Copy ID",
    "status_ready": "Ready",
    "about_title": "About Master Trader",
}


def create_main_window(config: Dict[str, object]) -> sg.Window:
    """Create the main application window."""
    sg.theme("DarkBlue3")
    menu_def = [
        ["File", [STRINGS["choose_csv"], STRINGS["refresh_csv"]]],
        ["Tools", ["(no tools)"]],
        ["Help", ["About"]],
    ]
    layout = [
        [sg.Menu(menu_def)],
        [
            sg.Text("Search"),
            sg.Input(key="-QUERY-", size=(40, 1)),
            sg.Button(STRINGS["search"], key="-SEARCH-", bind_return_key=True),
            sg.Button(STRINGS["clear"], key="-CLEAR-"),
            sg.Button(STRINGS["refresh_csv"], key="-REFRESH-"),
            sg.Button(STRINGS["copy_id"], key="-COPY-"),
        ],
        [
            sg.Table(
                values=[],
                headings=[
                    "Trading Symbol",
                    "Custom Symbol",
                    "Name",
                    "Security ID",
                ],
                key="-TABLE-",
                enable_events=True,
                expand_x=True,
                expand_y=True,
                justification="left",
                auto_size_columns=True,
            )
        ],
        [sg.StatusBar(STRINGS["status_ready"], key="-STATUS-", size=(60, 1))],
    ]
    window = sg.Window(
        STRINGS["app_title"],
        layout,
        resizable=True,
        finalize=True,
        size=tuple(config.get("window_size", (800, 600))),
    )
    window["-TABLE-"].bind("<Double-1>", "DOUBLE")
    return window


def run(window: sg.Window, repo: CsvRepository, config: Dict[str, object]) -> None:
    """Run the UI event loop."""
    logger = logging.getLogger("ui")
    current_results: List[InstrumentResult] = []
    status = window["-STATUS-"]

    def load_initial_csv() -> None:
        saved = config.get("csv_path")
        if saved:
            try:
                sg.popup_animated(sg.DEFAULT_BASE64_LOADING_GIF, message="Loading...", time_between_frames=100)
                repo.load_csv(str(saved))
                summary = repo.get_summary()
                status.update(f"Loaded {summary['row_count']} rows")
            except Exception as err:
                logger.exception("Failed to load CSV")
                sg.popup_error(str(err))
            finally:
                sg.popup_animated(None)
        else:
            choose_csv()

    def choose_csv() -> None:
        path = sg.popup_get_file(STRINGS["choose_csv"], file_types=(("CSV", "*.csv"),))
        if path:
            try:
                sg.popup_animated(sg.DEFAULT_BASE64_LOADING_GIF, message="Loading...", time_between_frames=100)
                repo.load_csv(path)
                config["csv_path"] = path
                summary = repo.get_summary()
                status.update(f"Loaded {summary['row_count']} rows")
            except Exception as err:
                logger.exception("Failed to load CSV")
                sg.popup_error(str(err))
            finally:
                sg.popup_animated(None)

    load_initial_csv()

    while True:
        event, values = window.read()
        if event == sg.WIN_CLOSED:
            config["window_size"] = window.size
            break
        if event in (STRINGS["choose_csv"],):
            choose_csv()
        elif event in (STRINGS["refresh_csv"], "-REFRESH-"):
            if config.get("csv_path"):
                try:
                    sg.popup_animated(sg.DEFAULT_BASE64_LOADING_GIF, message="Loading...", time_between_frames=100)
                    repo.load_csv(str(config.get("csv_path")))
                    summary = repo.get_summary()
                    status.update(f"Loaded {summary['row_count']} rows")
                except Exception as err:
                    logger.exception("Failed to refresh CSV")
                    sg.popup_error(str(err))
                finally:
                    sg.popup_animated(None)
        elif event == "About":
            sg.popup(
                STRINGS["about_title"],
                f"Config path: {CONFIG_PATH}",
                keep_on_top=True,
            )
        elif event in ("-SEARCH-",):
            query = values.get("-QUERY-", "")
            try:
                results = repo.search(query)
                current_results = results
                table_data = [
                    [r.trading_symbol, r.custom_symbol, r.name, r.security_id]
                    for r in results
                ]
                window["-TABLE-"].update(table_data)
                status.update(f"{len(results)} results for '{query}'")
            except Exception as err:
                logger.exception("Search failed")
                sg.popup_error(str(err))
        elif event == "-CLEAR-":
            window["-QUERY-"].update("")
            window["-TABLE-"].update([])
            status.update(STRINGS["status_ready"])
        elif event == "-TABLE-DOUBLE" or event == "-COPY-":
            selection = values.get("-TABLE-", [])
            if selection and 0 <= selection[0] < len(current_results):
                sec_id = current_results[selection[0]].security_id
                sg.clipboard_set(str(sec_id))
                status.update(f"Copied Security ID: {sec_id}")
    window.close()
