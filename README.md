# Device Data Scraper & Analyzer

A modular Python project designed to automatically log, parse, and analyze telemetry data from a hardware device via a web interface.

## Overview
Similar to an IoT device, it measures generation of electricity units by solar panels. The device provides a web dashboard accessible using a LAN IP address where status variables are injected into a `<script>` tag in the HTML source. This project:
1.  **Automates** the login process (manual intervention required for security).
2.  **Polls** the `/status.html` page at a configurable interval.
3.  **Parses** the raw HTML to extract specific JavaScript variables using Regex.
4.  **Stores** the data in a structured CSV file for historical tracking.
5.  **Analyzes** the data using Pandas to provide quick insights.

## How to run:
- Because the project requires the monitoring device connected with LAN to run successfully, screenshots are provided as part of the output of the program.
- Execution starts with running the `requirements.txt` file using the command `pip install -r requirements.txt` or its equivalent command for the respective package manager.
- Run the file `main.py` after connecting the monitoring device to an inverter (connected with a Solar Power Plant) and a Router for transmitting data.
- Following which, the file `dashboard.py` is intended to run in another terminal window (so that it does not terminate the execution of `main.py`), using the command `streamlit run dashboard.py`.
- If not opened automatically, the dashboard can be accessible using the address `localhost:8501`. The dashboard provides views for live electricity unit generation as well as generation on a specific date, alongside providing option to choose for previous week, specific month, and specific year.
