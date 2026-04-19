"""
SecureNode Dashboard — BMW CI2020 Design System
=================================================
Thread A — Angular, precision-engineered CustomTkinter dashboard.
Zero border-radius. BMW Blue for interactive elements only.
Dark showroom surfaces. Weight extremes (300/400/700/900).
Tight line-heights. German industrial confidence.
"""

import customtkinter as ctk
import queue
import logging
from datetime import datetime

from config import COLORS, FONTS, GUI_POLL_INTERVAL, BORDER_RADIUS
from policy import global_policy

logger = logging.getLogger("SecureNode.Dashboard")

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ─── BMW Design Constants ─────────────────────────────────────────────────────
R = BORDER_RADIUS  # 0 everywhere — angular geometry is non-negotiable


class StatCard(ctk.CTkFrame):
    """Angular stat card — sharp corners, BMW industrial precision."""

    def __init__(self, master, title, value="0", accent_color="#1c69d4", **kwargs):
        super().__init__(master, corner_radius=R,
                         fg_color=COLORS["bg_secondary"],
                         border_width=1, border_color=COLORS["border"],
                         **kwargs)
        self.grid_columnconfigure(0, weight=1)

        # Top accent line — 2px color bar
        self.accent_bar = ctk.CTkFrame(self, height=2, corner_radius=0,
                                        fg_color=accent_color)
        self.accent_bar.grid(row=0, column=0, sticky="ew")

        # Value — large, bold
        self.value_label = ctk.CTkLabel(
            self, text=value,
            font=ctk.CTkFont(family=FONTS["family"], size=36, weight="bold"),
            text_color=COLORS["text_primary"]
        )
        self.value_label.grid(row=1, column=0, padx=20, pady=(16, 0))

        # Title — uppercase micro label
        self.title_label = ctk.CTkLabel(
            self, text=title.upper(),
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_micro"]),
            text_color=COLORS["text_secondary"]
        )
        self.title_label.grid(row=2, column=0, padx=20, pady=(4, 16))

    def update_value(self, value):
        self.value_label.configure(text=str(value))


class StatusIndicator(ctk.CTkFrame):
    """Minimal status indicator — dot + label, BMW precision."""

    def __init__(self, master, label, active=False, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        dot_char = "///" if active else "---"
        dot_color = COLORS["status_active"] if active else COLORS["text_secondary"]

        self.dot_label = ctk.CTkLabel(
            self, text=dot_char,
            font=ctk.CTkFont(family=FONTS["family_mono"], size=8),
            text_color=dot_color, width=24
        )
        self.dot_label.pack(side="left", padx=(0, 6))

        self.text_label = ctk.CTkLabel(
            self, text=label.upper(),
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_micro"]),
            text_color=COLORS["text_secondary"]
        )
        self.text_label.pack(side="left")

    def set_active(self, active: bool):
        if active:
            self.dot_label.configure(text="///", text_color=COLORS["status_active"])
        else:
            self.dot_label.configure(text="---", text_color=COLORS["status_inactive"])


class ViolationRow(ctk.CTkFrame):
    """Sharp-cornered violation row — zero radius, industrial grid."""

    def __init__(self, master, violation: dict, **kwargs):
        super().__init__(master, corner_radius=R, fg_color=COLORS["bg_tertiary"],
                         height=40, **kwargs)
        self.grid_propagate(False)

        sev = violation.get("severity", "LOW")
        sev_colors = {
            "CRITICAL": COLORS["severity_critical"],
            "HIGH": COLORS["severity_high"],
            "MEDIUM": COLORS["severity_medium"],
            "LOW": COLORS["severity_low"],
        }
        sev_color = sev_colors.get(sev, COLORS["text_muted"])

        self.grid_columnconfigure((1, 2, 3, 4, 5), weight=1)
        self.grid_columnconfigure(6, weight=0)
        self.grid_rowconfigure(0, weight=1)

        font_mono = ctk.CTkFont(family=FONTS["family_mono"], size=FONTS["size_tiny"])
        font_body = ctk.CTkFont(family=FONTS["family"], size=FONTS["size_tiny"])

        # Severity edge — 3px left bar
        sev_bar = ctk.CTkFrame(self, width=3, corner_radius=0, fg_color=sev_color)
        sev_bar.grid(row=0, column=0, sticky="ns")

        # Timestamp
        ts = violation.get("timestamp", datetime.now())
        time_str = ts.strftime("%H:%M:%S")
        ctk.CTkLabel(self, text=time_str, font=font_mono,
                     text_color=COLORS["text_muted"], anchor="w",
                     width=68).grid(row=0, column=1, sticky="w", padx=(12, 8))

        # Action (COPY/PASTE)
        action = violation.get("action", "FILE").upper()
        act_color = COLORS["severity_high"] if action == "PASTE" else COLORS["accent_blue"]
        if action == "FILE": act_color = COLORS["text_secondary"]
        ctk.CTkLabel(self, text=action, font=font_mono,
                     text_color=act_color, anchor="w",
                     width=50).grid(row=0, column=2, sticky="w", padx=4)

        # Category
        cat = violation.get("category", "--")
        ctk.CTkLabel(self, text=cat, font=font_body,
                     text_color=COLORS["accent_blue"], anchor="w",
                     width=100).grid(row=0, column=3, sticky="w", padx=4)

        # Source
        src = violation.get("source_app", "--")[:25]
        ctk.CTkLabel(self, text=src, font=font_body,
                     text_color=COLORS["text_primary"], anchor="w",
                     width=130).grid(row=0, column=4, sticky="w", padx=4)

        # Destination
        dst = violation.get("dest_app", "--")[:25]
        dst_color = COLORS["severity_critical"] if violation.get("high_risk_dest") else COLORS["text_primary"]
        ctk.CTkLabel(self, text=dst, font=font_body,
                     text_color=dst_color, anchor="w",
                     width=130).grid(row=0, column=5, sticky="w", padx=4)

        # Severity tag — uppercase
        ctk.CTkLabel(self, text=sev, font=ctk.CTkFont(
                         family=FONTS["family"], size=FONTS["size_micro"], weight="bold"),
                     text_color=sev_color, anchor="e",
                     width=50).grid(row=0, column=6, sticky="e", padx=(4, 16))


class Dashboard(ctk.CTk):
    """
    SecureNode Dashboard — BMW CI2020 Design Language.
    Angular. Precise. Zero border-radius. Showroom darkness.
    """

    def __init__(self, event_queue: queue.Queue, engine_mode: str = "Hybrid",
                 on_close_callback=None):
        super().__init__()

        self.event_queue = event_queue
        self.engine_mode = engine_mode
        self.on_close_callback = on_close_callback
        self.violations = []
        self.start_time = datetime.now()

        # Counters
        self.total_count = 0
        self.critical_count = 0
        self.high_count = 0
        self.medium_count = 0

        # Window setup — sharp, dark, authoritative
        self.title("SECURENODE  //  DLP MONITOR")
        self.geometry("1220x740")
        self.minsize(1020, 620)
        self.configure(fg_color=COLORS["bg_primary"])
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # Layout — sidebar + main
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.main_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_primary"], corner_radius=R)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        
        self.settings_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_primary"], corner_radius=R)
        self.settings_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)

        self._build_sidebar()
        self._build_main_area()
        self._build_settings_area()
        
        self.show_dashboard()

        # Status indicators (to be updated externally)
        self.clipboard_status = None
        self.file_status = None
        self.nlp_status = None

        # Start polling
        self.after(GUI_POLL_INTERVAL, self._poll_queue)
        self.after(1000, self._update_uptime)

    # ── SIDEBAR — Darkest surface, BMW navigation ────────────────────────
    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=240, corner_radius=R,
                                fg_color=COLORS["sidebar_bg"],
                                border_width=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(8, weight=1)
        sidebar.grid_columnconfigure(0, weight=1)

        # ── Brand mark ──
        brand_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand_frame.grid(row=0, column=0, padx=24, pady=(32, 0), sticky="ew")

        ctk.CTkLabel(
            brand_frame, text="SECURENODE",
            font=ctk.CTkFont(family=FONTS["family"], size=18, weight="bold"),
            text_color=COLORS["text_primary"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand_frame, text="DLP  //  ENDPOINT SECURITY",
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_micro"]),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(2, 0))

        # ── Separator — 1px line ──
        ctk.CTkFrame(sidebar, height=1, corner_radius=0,
                     fg_color=COLORS["border"]).grid(
            row=1, column=0, sticky="ew", padx=24, pady=(24, 16))

        # ── Navigation — weight 900 equivalent (bold) ──
        self.nav_buttons = {}
        nav_items = [
            ("DASHBOARD", self.show_dashboard),
            ("SETTINGS", self.show_settings),
        ]
        for i, (label, cmd) in enumerate(nav_items):
            btn = ctk.CTkButton(
                sidebar, text=label, anchor="w",
                font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_nav"],
                                 weight="bold"),
                height=40, corner_radius=R,
                fg_color="transparent",
                hover_color=COLORS["sidebar_hover"],
                text_color=COLORS["text_muted"],
                border_width=0,
                command=cmd
            )
            btn.grid(row=2 + i, column=0, padx=16, pady=1, sticky="ew")
            self.nav_buttons[label] = btn

        # ── Separator ──
        ctk.CTkFrame(sidebar, height=1, corner_radius=0,
                     fg_color=COLORS["border"]).grid(
            row=6, column=0, sticky="ew", padx=24, pady=(16, 16))

        # ── Engine mode — BMW Blue accent ──
        mode_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        mode_frame.grid(row=7, column=0, padx=24, sticky="ew")

        ctk.CTkLabel(
            mode_frame, text="ENGINE MODE",
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_micro"]),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w")

        self.mode_label = ctk.CTkLabel(
            mode_frame, text=self.engine_mode.upper(),
            font=ctk.CTkFont(family=FONTS["family_mono"], size=FONTS["size_small"],
                             weight="bold"),
            text_color=COLORS["accent_blue"]
        )
        self.mode_label.pack(anchor="w", pady=(2, 0))

        # ── System status — bottom section ──
        status_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        status_frame.grid(row=9, column=0, padx=24, pady=(0, 12), sticky="sew")

        ctk.CTkLabel(
            status_frame, text="SYSTEM STATUS",
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_micro"],
                             weight="bold"),
            text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 8))

        self.nlp_status = StatusIndicator(status_frame, "NLP ENGINE", active=False)
        self.nlp_status.pack(anchor="w", pady=2)

        self.file_status = StatusIndicator(status_frame, "FILE MONITOR", active=False)
        self.file_status.pack(anchor="w", pady=2)

        self.clipboard_status = StatusIndicator(status_frame, "CLIPBOARD", active=False)
        self.clipboard_status.pack(anchor="w", pady=2)

        # ── Uptime — monospace, bottom ──
        self.uptime_label = ctk.CTkLabel(
            sidebar, text="UPTIME  00:00:00",
            font=ctk.CTkFont(family=FONTS["family_mono"], size=FONTS["size_micro"]),
            text_color=COLORS["text_secondary"]
        )
        self.uptime_label.grid(row=10, column=0, padx=24, pady=(8, 24), sticky="sw")

    # ── MAIN CONTENT — Showroom layout ───────────────────────────────────
    def _build_main_area(self):
        main = self.main_frame
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(2, weight=1)

        # ── HERO HEADER — uppercase display, weight 300 feel ──
        header = ctk.CTkFrame(main, fg_color="transparent", height=56)
        header.grid(row=0, column=0, sticky="ew", padx=32, pady=(28, 0))
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header, text="SECURITY DASHBOARD",
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_heading"]),
            text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, sticky="w")

        self.last_scan_label = ctk.CTkLabel(
            header, text="LAST SCAN  //  --:--:--",
            font=ctk.CTkFont(family=FONTS["family_mono"], size=FONTS["size_micro"]),
            text_color=COLORS["text_secondary"]
        )
        self.last_scan_label.grid(row=0, column=2, sticky="e")

        # Thin separator under header
        ctk.CTkFrame(main, height=1, corner_radius=0,
                     fg_color=COLORS["border"]).grid(
            row=0, column=0, sticky="sew", padx=32, pady=(56, 0))

        # ── STAT CARDS — Angular, industrial grid ──
        cards_frame = ctk.CTkFrame(main, fg_color="transparent")
        cards_frame.grid(row=1, column=0, sticky="ew", padx=32, pady=(20, 0))
        for i in range(4):
            cards_frame.grid_columnconfigure(i, weight=1)

        self.card_total = StatCard(
            cards_frame, "TOTAL VIOLATIONS", "0",
            accent_color=COLORS["accent_blue"])
        self.card_total.grid(row=0, column=0, padx=(0, 6), pady=0, sticky="ew")

        self.card_critical = StatCard(
            cards_frame, "CRITICAL", "0",
            accent_color=COLORS["severity_critical"])
        self.card_critical.grid(row=0, column=1, padx=6, pady=0, sticky="ew")

        self.card_high = StatCard(
            cards_frame, "HIGH", "0",
            accent_color=COLORS["severity_high"])
        self.card_high.grid(row=0, column=2, padx=6, pady=0, sticky="ew")

        self.card_medium = StatCard(
            cards_frame, "MEDIUM", "0",
            accent_color=COLORS["severity_medium"])
        self.card_medium.grid(row=0, column=3, padx=(6, 0), pady=0, sticky="ew")

        # ── VIOLATION LOG — Angular container, no radius ──
        log_container = ctk.CTkFrame(main, fg_color=COLORS["bg_secondary"],
                                      corner_radius=R, border_width=1,
                                      border_color=COLORS["border"])
        log_container.grid(row=2, column=0, sticky="nsew", padx=32, pady=(16, 8))
        log_container.grid_columnconfigure(0, weight=1)
        log_container.grid_rowconfigure(2, weight=1)

        # Log header bar
        log_header = ctk.CTkFrame(log_container, fg_color=COLORS["bg_tertiary"],
                                   corner_radius=R, height=36)
        log_header.grid(row=0, column=0, sticky="ew")
        log_header.grid_propagate(False)
        log_header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            log_header, text="  VIOLATION LOG",
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_small"],
                             weight="bold"),
            text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, sticky="w", padx=(16, 0), pady=8)

        self.log_count_label = ctk.CTkLabel(
            log_header, text="0 EVENTS",
            font=ctk.CTkFont(family=FONTS["family_mono"], size=FONTS["size_micro"]),
            text_color=COLORS["text_secondary"]
        )
        self.log_count_label.grid(row=0, column=2, sticky="e", padx=16, pady=8)

        # Column headers — uppercase, micro, industrial
        col_frame = ctk.CTkFrame(log_container, fg_color="transparent", height=24)
        col_frame.grid(row=1, column=0, sticky="ew", padx=8, pady=(8, 0))
        col_frame.grid_propagate(False)
        col_frame.grid_columnconfigure((1, 2, 3, 4, 5), weight=1)
        col_frame.grid_columnconfigure(6, weight=0)
        col_frame.grid_rowconfigure(0, weight=1)

        hdr_font = ctk.CTkFont(family=FONTS["family"], size=FONTS["size_micro"],
                                weight="bold")
        headers = [("", 3), ("TIME", 68), ("ACTION", 50), ("CATEGORY", 100),
                   ("SOURCE", 130), ("DESTINATION", 130), ("SEV", 50)]
        for i, (txt, w) in enumerate(headers):
            ctk.CTkLabel(col_frame, text=txt, font=hdr_font,
                         text_color=COLORS["text_secondary"], anchor="w",
                         width=w).grid(row=0, column=i, sticky="w", padx=4)

        # Scrollable log — sharp corners
        self.log_scroll = ctk.CTkScrollableFrame(
            log_container, fg_color="transparent", corner_radius=R,
            scrollbar_button_color=COLORS["bg_tertiary"],
            scrollbar_button_hover_color=COLORS["accent_blue"]
        )
        self.log_scroll.grid(row=2, column=0, sticky="nsew", padx=4, pady=(4, 8))
        self.log_scroll.grid_columnconfigure(0, weight=1)

        # Empty state — whispered authority
        self.empty_label = ctk.CTkLabel(
            self.log_scroll,
            text="NO VIOLATIONS DETECTED  //  SYSTEM MONITORING ACTIVE",
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_body"]),
            text_color=COLORS["text_secondary"]
        )
        self.empty_label.grid(row=0, column=0, pady=48)

        # ── ACTIVITY FEED — Bottom bar, monospace industrial ──
        feed_frame = ctk.CTkFrame(main, fg_color=COLORS["bg_secondary"],
                                   corner_radius=R, border_width=1,
                                   border_color=COLORS["border"], height=110)
        feed_frame.grid(row=3, column=0, sticky="ew", padx=32, pady=(0, 16))
        feed_frame.grid_propagate(False)
        feed_frame.grid_columnconfigure(0, weight=1)
        feed_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            feed_frame, text="  ACTIVITY FEED",
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_small"],
                             weight="bold"),
            text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(10, 0))

        self.feed_text = ctk.CTkTextbox(
            feed_frame, fg_color="transparent", height=60, corner_radius=R,
            font=ctk.CTkFont(family=FONTS["family_mono"], size=FONTS["size_tiny"]),
            text_color=COLORS["text_muted"], wrap="word",
            activate_scrollbars=True
        )
        self.feed_text.grid(row=1, column=0, sticky="nsew", padx=12, pady=(4, 8))
        self.feed_text.configure(state="disabled")
        self._feed_line(f"SECURENODE INITIALIZED  //  ENGINE: {self.engine_mode.upper()}")

    # ── SETTINGS CONTENT ─────────────────────────────────────────────────
    def _build_settings_area(self):
        settings = self.settings_frame
        settings.grid_columnconfigure(0, weight=1)
        settings.grid_rowconfigure(2, weight=1)
        
        # Header
        header = ctk.CTkFrame(settings, fg_color="transparent", height=56)
        header.grid(row=0, column=0, sticky="ew", padx=32, pady=(28, 0))
        ctk.CTkLabel(
            header, text="SETTINGS",
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_heading"]),
            text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkFrame(settings, height=1, corner_radius=0, fg_color=COLORS["border"]).grid(
            row=0, column=0, sticky="sew", padx=32, pady=(56, 0))

        # Mode Selection
        mode_frame = ctk.CTkFrame(settings, fg_color="transparent")
        mode_frame.grid(row=1, column=0, sticky="ew", padx=32, pady=24)
        
        ctk.CTkLabel(
            mode_frame, text="MONITORING POLICY",
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_small"], weight="bold"),
            text_color=COLORS["text_secondary"]
        ).grid(row=0, column=0, sticky="w", pady=(0, 16))

        self.mode_var = ctk.StringVar(value=global_policy.mode)
        
        def mode_changed():
            global_policy.set_mode(self.mode_var.get())
            self._feed_line(f"POLICY CHANGED  //  MODE: {global_policy.mode.upper()}")

        rb_general = ctk.CTkRadioButton(
            mode_frame, text="General (Monitor all files and clipboard activity)", 
            variable=self.mode_var, value="general", command=mode_changed,
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_body"]),
            fg_color=COLORS["accent_blue"], hover_color=COLORS["accent_focus"]
        )
        rb_general.grid(row=1, column=0, sticky="w", pady=4)
        
        rb_specific = ctk.CTkRadioButton(
            mode_frame, text="Specific (Only monitor selected files and folders)", 
            variable=self.mode_var, value="specific", command=mode_changed,
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_body"]),
            fg_color=COLORS["accent_blue"], hover_color=COLORS["accent_focus"]
        )
        rb_specific.grid(row=2, column=0, sticky="w", pady=4)

        # File List
        list_frame = ctk.CTkFrame(settings, fg_color=COLORS["bg_secondary"], corner_radius=R, border_width=1, border_color=COLORS["border"])
        list_frame.grid(row=2, column=0, sticky="nsew", padx=32, pady=(0, 32))
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(1, weight=1)
        
        list_header = ctk.CTkFrame(list_frame, fg_color=COLORS["bg_tertiary"], corner_radius=R, height=36)
        list_header.grid(row=0, column=0, sticky="ew")
        list_header.grid_propagate(False)
        ctk.CTkLabel(
            list_header, text="  SPECIFIC TARGETS",
            font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_small"], weight="bold"),
            text_color=COLORS["text_primary"]
        ).pack(side="left", padx=8)

        # Toolbar
        toolbar = ctk.CTkFrame(list_header, fg_color="transparent")
        toolbar.pack(side="right", padx=8)
        
        def add_file():
            path = ctk.filedialog.askopenfilename()
            if path:
                global_policy.add_path(path)
                self._update_paths_list()
        
        def add_folder():
            path = ctk.filedialog.askdirectory()
            if path:
                global_policy.add_path(path)
                self._update_paths_list()

        def remove_selected():
            for p in self.selected_paths:
                global_policy.remove_path(p)
            self.selected_paths.clear()
            self._update_paths_list()

        ctk.CTkButton(toolbar, text="ADD FILE", width=80, height=24, command=add_file, corner_radius=0, fg_color=COLORS["accent_blue"]).pack(side="left", padx=4)
        ctk.CTkButton(toolbar, text="ADD FOLDER", width=80, height=24, command=add_folder, corner_radius=0, fg_color=COLORS["accent_blue"]).pack(side="left", padx=4)
        ctk.CTkButton(toolbar, text="REMOVE", width=80, height=24, command=remove_selected, corner_radius=0, fg_color=COLORS["severity_critical"]).pack(side="left", padx=4)

        self.paths_scroll = ctk.CTkScrollableFrame(list_frame, fg_color="transparent")
        self.paths_scroll.grid(row=1, column=0, sticky="nsew", padx=4, pady=4)
        self.paths_scroll.grid_columnconfigure(0, weight=1)
        
        self.selected_paths = set()
        self._update_paths_list()

    def _update_paths_list(self):
        for widget in self.paths_scroll.winfo_children():
            widget.destroy()
            
        paths = global_policy.get_paths()
        if not paths:
            ctk.CTkLabel(
                self.paths_scroll, text="NO TARGETS CONFIGURED",
                font=ctk.CTkFont(family=FONTS["family"], size=FONTS["size_body"]), text_color=COLORS["text_secondary"]
            ).grid(row=0, column=0, pady=24)
            return
            
        for i, p in enumerate(paths):
            def toggle_path(path=p):
                if path in self.selected_paths:
                    self.selected_paths.remove(path)
                else:
                    self.selected_paths.add(path)
                    
            chk = ctk.CTkCheckBox(
                self.paths_scroll, text=p, font=ctk.CTkFont(family=FONTS["family_mono"], size=FONTS["size_body"]),
                text_color=COLORS["text_primary"], command=toggle_path, fg_color=COLORS["accent_blue"], hover_color=COLORS["accent_focus"]
            )
            chk.grid(row=i, column=0, sticky="w", padx=8, pady=4)
            if p in self.selected_paths:
                chk.select()

    def show_dashboard(self):
        self.settings_frame.grid_remove()
        self.main_frame.grid()
        self.nav_buttons["DASHBOARD"].configure(fg_color=COLORS["sidebar_active"], text_color=COLORS["text_primary"])
        self.nav_buttons["SETTINGS"].configure(fg_color="transparent", text_color=COLORS["text_muted"])

    def show_settings(self):
        self.main_frame.grid_remove()
        self.settings_frame.grid()
        self.nav_buttons["SETTINGS"].configure(fg_color=COLORS["sidebar_active"], text_color=COLORS["text_primary"])
        self.nav_buttons["DASHBOARD"].configure(fg_color="transparent", text_color=COLORS["text_muted"])

    # ── Queue Polling ────────────────────────────────────────────────────
    def _poll_queue(self):
        """Poll the shared queue for new violations."""
        batch = []
        try:
            while True:
                item = self.event_queue.get_nowait()
                batch.append(item)
        except queue.Empty:
            pass

        for v in batch:
            self._handle_violation(v)

        self.after(GUI_POLL_INTERVAL, self._poll_queue)

    def _handle_violation(self, v: dict):
        """Process a single violation event."""
        source = v.get("source", "")

        # Update activity feed for all events
        ts = v["timestamp"].strftime("%H:%M:%S")
        cat = v.get("category", "")
        src = v.get("source_app", "")
        dst = v.get("dest_app", "")
        sev = v.get("severity", "LOW")
        action = v.get("action", "FILE").upper()
        self._feed_line(f"[{ts}]  {sev}  //  {action}  //  {cat}  //  {src}  >  {dst}")
        self.last_scan_label.configure(text=f"LAST SCAN  //  {ts}")

        # Only count real violations (not informational file events)
        if source in ("clipboard", "file_monitor"):
            self.violations.append(v)
            self.total_count += 1
            if sev == "CRITICAL":
                self.critical_count += 1
            elif sev == "HIGH":
                self.high_count += 1
            elif sev == "MEDIUM":
                self.medium_count += 1

            # Update cards
            self.card_total.update_value(self.total_count)
            self.card_critical.update_value(self.critical_count)
            self.card_high.update_value(self.high_count)
            self.card_medium.update_value(self.medium_count)

            # Add row to log
            if self.total_count == 1:
                self.empty_label.grid_forget()

            row = ViolationRow(self.log_scroll, v)
            row.grid(row=0, column=0, sticky="ew", pady=(0, 2))
            # Move new rows to top
            for idx, child in enumerate(reversed(self.log_scroll.winfo_children())):
                child.grid_configure(row=idx)

            self.log_count_label.configure(text=f"{self.total_count} EVENTS")

    def _feed_line(self, text: str):
        """Append a line to the activity feed."""
        self.feed_text.configure(state="normal")
        self.feed_text.insert("end", text + "\n")
        self.feed_text.see("end")
        self.feed_text.configure(state="disabled")

    def _update_uptime(self):
        """Update the uptime counter — monospace precision."""
        delta = datetime.now() - self.start_time
        hours, rem = divmod(int(delta.total_seconds()), 3600)
        mins, secs = divmod(rem, 60)
        self.uptime_label.configure(text=f"UPTIME  {hours:02d}:{mins:02d}:{secs:02d}")
        self.after(1000, self._update_uptime)

    def set_status(self, nlp=None, file_mon=None, clipboard=None):
        """Update system status indicators."""
        if nlp is not None and self.nlp_status:
            self.nlp_status.set_active(nlp)
        if file_mon is not None and self.file_status:
            self.file_status.set_active(file_mon)
        if clipboard is not None and self.clipboard_status:
            self.clipboard_status.set_active(clipboard)

    def _on_close(self):
        """Handle window close."""
        if self.on_close_callback:
            self.on_close_callback()
        self.destroy()
