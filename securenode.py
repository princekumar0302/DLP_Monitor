"""
SecureNode — Main Entry Point
===============================
Orchestrates all components: Detection Engine, Clipboard Monitor,
File Monitor, and the Dashboard GUI. Manages graceful startup/shutdown.

Usage:
    python securenode.py
"""

import sys
import os
import queue
import logging
import threading
from datetime import datetime

# Ensure project directory is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import MONITORED_DIR, VAULT_DIR, HIGH_RISK_APPS, CLIPBOARD_POLL_INTERVAL
from detection_engine import HybridEngine
from clipboard_monitor import ClipboardMonitor
from file_monitor import FileMonitor
from dashboard import Dashboard

# ─── Logging Setup ───────────────────────────────────────────────────────────
LOG_FORMAT = "%(asctime)s | %(name)-28s | %(levelname)-7s | %(message)s"

# Force UTF-8 encoding for console output on Windows
import io
if sys.stdout and hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

logging.basicConfig(
    level=logging.INFO,
    format=LOG_FORMAT,
    datefmt="%H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("SecureNode")


def main():
    logger.info("=" * 60)
    logger.info("  SecureNode DLP Monitor — Starting Up")
    logger.info("=" * 60)

    # Create vault directory if needed
    os.makedirs(VAULT_DIR, exist_ok=True)
    logger.info(f"[DIR] Monitored directory: {MONITORED_DIR}")
    logger.info(f"[DIR] Vault directory: {VAULT_DIR}")

    # ── Step 1: Initialize Detection Engine ──────────────────────────
    engine = HybridEngine()

    # ── Step 2: Shared event queue ───────────────────────────────────
    event_queue = queue.Queue()

    # ── Step 3: Initialize monitors ──────────────────────────────────
    clipboard_mon = ClipboardMonitor(
        detection_engine=engine,
        event_queue=event_queue,
        poll_interval=CLIPBOARD_POLL_INTERVAL,
        high_risk_apps=HIGH_RISK_APPS,
    )

    file_mon = FileMonitor(
        detection_engine=engine,
        event_queue=event_queue,
        watch_path=MONITORED_DIR,
        recursive=True,
    )

    # ── Step 4: Shutdown handler ─────────────────────────────────────
    def shutdown():
        logger.info("[STOP] Shutdown signal received — stopping all threads...")
        clipboard_mon.stop()
        file_mon.stop()
        logger.info("[OK] All threads stopped. Goodbye!")

    # ── Step 5: Start background threads ─────────────────────────────
    logger.info("[START] Starting background monitors...")

    file_mon.start()
    clipboard_mon.start()

    # ── Step 6: Launch GUI on main thread ────────────────────────────
    logger.info("[GUI] Launching dashboard...")
    app = Dashboard(
        event_queue=event_queue,
        engine_mode=engine.mode,
        on_close_callback=shutdown,
    )

    # Update status indicators
    app.set_status(
        nlp=engine.nlp_available,
        file_mon=file_mon.active,
        clipboard=True,
    )

    # Update status after a short delay to let threads settle
    def refresh_status():
        app.set_status(
            nlp=engine.nlp_available,
            file_mon=file_mon.active,
            clipboard=clipboard_mon.active,
        )
        app.after(3000, refresh_status)

    app.after(1000, refresh_status)

    # Run the GUI event loop (blocks until window is closed)
    try:
        app.mainloop()
    except KeyboardInterrupt:
        shutdown()


if __name__ == "__main__":
    main()
