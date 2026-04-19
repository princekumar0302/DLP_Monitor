import os
import threading

class PolicyConfig:
    def __init__(self):
        self.lock = threading.Lock()
        self.mode = "general"
        self.paths = set()
        self._cached_basenames = set()

    def set_mode(self, mode: str):
        with self.lock:
            self.mode = mode

    def add_path(self, path: str):
        path = os.path.abspath(path)
        with self.lock:
            self.paths.add(path)
            self._update_cache_for_path(path)

    def remove_path(self, path: str):
        path = os.path.abspath(path)
        with self.lock:
            self.paths.discard(path)
            self._rebuild_cache()

    def get_paths(self):
        with self.lock:
            return list(self.paths)

    def _update_cache_for_path(self, path):
        if os.path.isfile(path):
            self._cached_basenames.add(os.path.basename(path).lower())
        elif os.path.isdir(path):
            for root, _, files in os.walk(path):
                for f in files:
                    self._cached_basenames.add(f.lower())

    def _rebuild_cache(self):
        self._cached_basenames.clear()
        for p in self.paths:
            self._update_cache_for_path(p)

    def is_file_monitored(self, filepath):
        with self.lock:
            if self.mode == "general": return True
            filepath = os.path.abspath(filepath).lower()
            for p in self.paths:
                p_lower = p.lower()
                if filepath == p_lower or filepath.startswith(p_lower + os.sep):
                    return True
            return False

    def is_window_monitored(self, window_title):
        with self.lock:
            if self.mode == "general": return True
            if not window_title or window_title == "Unknown":
                return True # Better safe than sorry if we can't identify the window
            wt_lower = window_title.lower()
            for basename in self._cached_basenames:
                if basename in wt_lower:
                    return True
            return False

global_policy = PolicyConfig()
