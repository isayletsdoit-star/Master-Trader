# Master Trader Desktop Template

Starter template for a Windows desktop app to quickly search and copy security IDs from a broker CSV file.

## Features
- Load large instrument CSV files with pandas
- Search across trading symbol, custom symbol and name with fuzzy matching
- Double–click rows or use **Copy ID** to copy the security identifier
- Remembers last CSV path and window size across launches
- Rotating log file and JSON configuration for easy diagnostics

## Installation
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

## Running
```bash
python -m app.main
```

## Configuration & Logs
- Config: `~/.codex_trader_app/config.json`
- Logs: `logs/app.log`

## Building an executable
```bash
pyinstaller --onefile -w app/main.py
```
The executable will be created in the `dist` folder.

## Smoke Test
1. Launch the app.
2. Choose a CSV file exported from your broker.
3. Type part of a known symbol (e.g. `NIFTY 02`) and press **Search**.
4. Double–click a result to copy its `SEM_SMST_SECURITY_ID`.

