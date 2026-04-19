"""
SecureNode Clipboard Monitor
======================================================
Thread C — Copy/Paste tracking using WM_CLIPBOARDUPDATE and keyboard hooks.
This reliably detects when a user copies sensitive data, and tracks exactly
when and where they paste it.
"""

import threading
import queue
import logging
import ctypes
from datetime import datetime
import time

import keyboard
import win32gui
import win32api
import win32con
import win32clipboard

from policy import global_policy

logger = logging.getLogger("SecureNode.Clipboard")

WM_CLIPBOARDUPDATE = 0x031D

class ClipboardMonitor:
    def __init__(self, detection_engine, event_queue: queue.Queue,
                 poll_interval: float = 0.5, high_risk_apps: list = None):
        self.engine = detection_engine
        self.event_queue = event_queue
        self.high_risk_apps = [app.lower() for app in (high_risk_apps or [])]
        self._thread = None
        self.active = False
        self._hwnd = None

        self._last_sensitive_copy_text = ""
        self._last_sensitive_copy_source = ""

    def _get_active_window(self) -> str:
        try:
            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)
            return title if title else "Unknown"
        except Exception:
            return "Unknown"

    def _is_high_risk(self, window_title: str) -> bool:
        title_lower = window_title.lower()
        return any(app in title_lower for app in self.high_risk_apps)

    def _escalate_severity(self, base_severity: str, dest_is_risky: bool) -> str:
        if dest_is_risky:
            return "CRITICAL"
        return base_severity

    def _extract_app_name(self, window_title: str) -> str:
        if not window_title or window_title == "Unknown":
            return "Unknown"
        parts = window_title.split(" - ")
        if len(parts) >= 2:
            app_name = parts[-1].strip()
            if "." in app_name and len(app_name) < 20:
                return parts[-2].strip() if len(parts) > 2 else app_name
            return app_name
        parts = window_title.split(" – ")
        if len(parts) >= 2:
            return parts[-1].strip()
        return window_title[:50]

    def _read_clipboard_text(self):
        try:
            win32clipboard.OpenClipboard(0)
            if not win32clipboard.IsClipboardFormatAvailable(win32con.CF_UNICODETEXT):
                win32clipboard.CloseClipboard()
                return ""
            data = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
            win32clipboard.CloseClipboard()
            return data
        except Exception:
            try:
                win32clipboard.CloseClipboard()
            except:
                pass
            return ""

    def _wndproc(self, hwnd, msg, wparam, lparam):
        try:
            if msg == WM_CLIPBOARDUPDATE:
                self._on_copy_detected()
                return 0
            elif msg == win32con.WM_DESTROY:
                win32gui.PostQuitMessage(0)
                return 0
        except Exception as e:
            logger.error(f"WndProc error: {e}")
            
        return win32gui.DefWindowProc(hwnd, msg, wparam, lparam)

    def _on_copy_detected(self):
        source_app = self._get_active_window()
        
        if not global_policy.is_window_monitored(source_app):
            self._last_sensitive_copy_text = ""
            return

        data = self._read_clipboard_text()
        if not data:
            return

        detections = self.engine.analyze(data)
        if detections:
            self._last_sensitive_copy_text = data
            self._last_sensitive_copy_source = source_app

            for det in detections:
                violation = {
                    "timestamp": datetime.now(),
                    "source": "clipboard",
                    "action": "COPY",
                    "category": det.category,
                    "source_app": self._extract_app_name(source_app),
                    "dest_app": "Clipboard Memory",
                    "severity": det.severity,
                    "preview": data[:80].replace("\n", " "),
                    "file_path": "",
                    "detector": det.detector,
                    "matched_text": det.matched_text,
                    "description": det.description,
                    "high_risk_dest": False,
                }
                self.event_queue.put(violation)
            logger.info(f"[CLIP] Sensitive COPY detected from {source_app}")
        else:
            self._last_sensitive_copy_text = ""

    def _on_paste_detected(self, e=None):
        # Give the OS a tiny fraction of a second to focus the window if needed
        time.sleep(0.05)
        
        data = self._read_clipboard_text()
        if not data or not self._last_sensitive_copy_text:
            return
            
        # Verify the clipboard still holds the sensitive data we tracked
        if data != self._last_sensitive_copy_text:
            return
            
        dest_app = self._get_active_window()
        dest_is_risky = self._is_high_risk(dest_app)
        
        detections = self.engine.analyze(data)
        if detections:
            for det in detections:
                severity = self._escalate_severity(det.severity, dest_is_risky)
                violation = {
                    "timestamp": datetime.now(),
                    "source": "clipboard",
                    "action": "PASTE",
                    "category": det.category,
                    "source_app": self._extract_app_name(self._last_sensitive_copy_source),
                    "dest_app": self._extract_app_name(dest_app),
                    "severity": severity,
                    "preview": data[:80].replace("\n", " "),
                    "file_path": "",
                    "detector": det.detector,
                    "matched_text": det.matched_text,
                    "description": det.description,
                    "high_risk_dest": dest_is_risky,
                }
                self.event_queue.put(violation)
            logger.warning(f"[ALERT] Sensitive PASTE detected into {dest_app}")


    def _monitor_loop(self):
        logger.info("[CLIP] Clipboard monitor started (Keyboard Hook Engine)")
        self.active = True

        # Register global keyboard hooks for pasting
        try:
            keyboard.add_hotkey('ctrl+v', self._on_paste_detected, suppress=False)
            keyboard.add_hotkey('shift+insert', self._on_paste_detected, suppress=False)
        except Exception as e:
            logger.error(f"Failed to register keyboard hooks: {e}")

        # Register window class for message loop
        wc = win32gui.WNDCLASS()
        wc.lpfnWndProc = self._wndproc
        wc.lpszClassName = "SecureNodeClipboardMonitor"
        wc.hInstance = win32api.GetModuleHandle(None)

        try:
            win32gui.RegisterClass(wc)
        except Exception:
            pass

        self._hwnd = win32gui.CreateWindow(
            "SecureNodeClipboardMonitor", "SecureNode Clipboard Listener",
            0, 0, 0, 0, 0,
            0, 0, wc.hInstance, None
        )

        ctypes.windll.user32.AddClipboardFormatListener(self._hwnd)
        win32gui.PumpMessages()

        # Cleanup
        ctypes.windll.user32.RemoveClipboardFormatListener(self._hwnd)
        keyboard.unhook_all()
        self.active = False
        logger.info("[CLIP] Clipboard monitor stopped")

    def start(self):
        if self._thread and self._thread.is_alive():
            logger.warning("Clipboard monitor is already running")
            return

        self._thread = threading.Thread(
            target=self._monitor_loop,
            name="ClipboardMonitor",
            daemon=True
        )
        self._thread.start()

    def stop(self):
        if self._hwnd:
            win32gui.SendMessage(self._hwnd, win32con.WM_DESTROY, 0, 0)
        if self._thread:
            self._thread.join(timeout=3)
