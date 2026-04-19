"""
SecureNode File Monitor
========================
Thread B — Real-time file system watcher using the Watchdog API.
Monitors the designated directory for modifications to sensitive files
and runs detection analysis on their content.
"""

import threading
import queue
import logging
import os
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from config import MONITORED_EXTENSIONS
from policy import global_policy

logger = logging.getLogger("SecureNode.FileMonitor")


class SensitiveFileHandler(FileSystemEventHandler):
    """
    Custom file event handler that detects sensitive data
    in modified or newly created files.
    """

    def __init__(self, detection_engine, event_queue: queue.Queue,
                 monitored_extensions: set = None):
        super().__init__()
        self.engine = detection_engine
        self.event_queue = event_queue
        self.extensions = monitored_extensions or MONITORED_EXTENSIONS
        # Skip our own application files
        self._skip_files = {
            "securenode.py", "config.py", "detection_engine.py",
            "clipboard_monitor.py", "file_monitor.py", "dashboard.py",
            "requirements.txt",
        }

    def _should_monitor(self, path: str) -> bool:
        """Check if the file should be monitored based on policy and extension."""
        if not global_policy.is_file_monitored(path):
            return False

        if os.path.isdir(path):
            return False
        basename = os.path.basename(path).lower()
        if basename in self._skip_files:
            return False
        _, ext = os.path.splitext(path)
        return ext.lower() in self.extensions

    def _read_file_content(self, path: str) -> str:
        """Safely read file content with encoding handling."""
        try:
            # Try UTF-8 first, then fallback
            for encoding in ["utf-8", "utf-16", "latin-1"]:
                try:
                    with open(path, "r", encoding=encoding) as f:
                        return f.read()
                except UnicodeDecodeError:
                    continue
            return ""
        except (PermissionError, FileNotFoundError, OSError) as e:
            logger.debug(f"Could not read {path}: {e}")
            return ""

    def _scan_file(self, path: str, event_type: str):
        """Scan a file for sensitive data and queue violations."""
        content = self._read_file_content(path)
        if not content:
            return

        detections = self.engine.analyze(content)
        for det in detections:
            violation = {
                "timestamp": datetime.now(),
                "source": "file_monitor",
                "category": det.category,
                "source_app": f"File: {os.path.basename(path)}",
                "dest_app": event_type,
                "severity": det.severity,
                "preview": det.matched_text[:80],
                "file_path": path,
                "detector": det.detector,
                "matched_text": det.matched_text,
                "description": det.description,
                "high_risk_dest": False,
            }
            self.event_queue.put(violation)
            logger.warning(
                f"[FILE] File violation: {det.category} in "
                f"{os.path.basename(path)} ({event_type}) | Severity: {det.severity}"
            )

        # Also log the file event itself (informational)
        info_event = {
            "timestamp": datetime.now(),
            "source": "file_event",
            "category": "FILE_ACTIVITY",
            "source_app": os.path.basename(path),
            "dest_app": event_type,
            "severity": "LOW" if not detections else detections[0].severity,
            "preview": f"{event_type}: {os.path.basename(path)}",
            "file_path": path,
            "detector": "watchdog",
            "matched_text": "",
            "description": f"File {event_type.lower()}",
            "high_risk_dest": False,
        }
        self.event_queue.put(info_event)

    def on_modified(self, event):
        if self._should_monitor(event.src_path):
            logger.info(f"[MOD] File modified: {event.src_path}")
            self._scan_file(event.src_path, "Modified")

    def on_created(self, event):
        if self._should_monitor(event.src_path):
            logger.info(f"[NEW] File created: {event.src_path}")
            self._scan_file(event.src_path, "Created")

    def on_deleted(self, event):
        if self._should_monitor(event.src_path):
            logger.info(f"[DEL] File deleted: {event.src_path}")
            info_event = {
                "timestamp": datetime.now(),
                "source": "file_event",
                "category": "FILE_DELETED",
                "source_app": os.path.basename(event.src_path),
                "dest_app": "Deleted",
                "severity": "MEDIUM",
                "preview": f"Deleted: {os.path.basename(event.src_path)}",
                "file_path": event.src_path,
                "detector": "watchdog",
                "matched_text": "",
                "description": "Sensitive file deleted",
                "high_risk_dest": False,
            }
            self.event_queue.put(info_event)

    def on_moved(self, event):
        if self._should_monitor(event.src_path) or self._should_monitor(event.dest_path):
            logger.info(f"[MOVE] File moved: {event.src_path} -> {event.dest_path}")
            info_event = {
                "timestamp": datetime.now(),
                "source": "file_event",
                "category": "FILE_MOVED",
                "source_app": os.path.basename(event.src_path),
                "dest_app": os.path.basename(event.dest_path),
                "severity": "MEDIUM",
                "preview": f"Moved: {os.path.basename(event.src_path)} → {os.path.basename(event.dest_path)}",
                "file_path": event.dest_path,
                "detector": "watchdog",
                "matched_text": "",
                "description": "File moved/renamed",
                "high_risk_dest": False,
            }
            self.event_queue.put(info_event)
            # Scan the destination file
            if self._should_monitor(event.dest_path):
                self._scan_file(event.dest_path, "Moved")


class FileMonitor:
    """
    Manages the Watchdog Observer for monitoring the designated directory.
    Runs the observer in a background thread.
    """

    def __init__(self, detection_engine, event_queue: queue.Queue,
                 watch_path: str, recursive: bool = True):
        self.watch_path = watch_path
        self.recursive = recursive
        self.event_handler = SensitiveFileHandler(detection_engine, event_queue)
        self.observer = Observer()
        self.active = False

    def start(self):
        """Start the file system observer."""
        if self.active:
            logger.warning("File monitor is already running")
            return

        # Ensure the watch directory exists
        os.makedirs(self.watch_path, exist_ok=True)

        self.observer.schedule(
            self.event_handler,
            self.watch_path,
            recursive=self.recursive
        )
        self.observer.daemon = True
        self.observer.start()
        self.active = True
        logger.info(f"[WATCH] File monitor started -- watching: {self.watch_path}")

    def stop(self):
        """Stop the file system observer gracefully."""
        if self.observer.is_alive():
            self.observer.stop()
            self.observer.join(timeout=3)
        self.active = False
        logger.info("[WATCH] File monitor stopped")
