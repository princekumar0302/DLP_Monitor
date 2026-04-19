"""
SecureNode Configuration
========================
Central configuration for detection patterns, application lists,
UI color scheme, severity levels, and monitored paths.
"""

import os
import re

# ─── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MONITORED_DIR = BASE_DIR  # Monitor the project workspace itself
VAULT_DIR = os.path.join(BASE_DIR, "vault")

# To monitor a single specific file instead of a whole directory, set this to the file's absolute path.
# Set to None to monitor the entire MONITORED_DIR.
SPECIFIC_FILE_TO_MONITOR = os.path.join(VAULT_DIR, "sample_data.txt")


# ─── Monitored File Extensions ───────────────────────────────────────────────
MONITORED_EXTENSIONS = {".txt", ".csv", ".log", ".doc", ".docx", ".md", ".json", ".xml"}

# ─── Detection Patterns (Compiled Regex) ─────────────────────────────────────
PATTERNS = {
    "AADHAAR": {
        "regex": re.compile(r"\b\d{4}\s\d{4}\s\d{4}\b"),
        "description": "Indian Aadhaar ID (12-digit)",
        "severity": "CRITICAL",
    },
    "CREDIT_CARD": {
        "regex": re.compile(r"\b(?:\d[ -]*?){13,16}\b"),
        "description": "Credit/Debit Card Number (13-16 digits)",
        "severity": "CRITICAL",
    },
    "EMAIL": {
        "regex": re.compile(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
        ),
        "description": "Email Address",
        "severity": "HIGH",
    },
    "PHONE_IN": {
        "regex": re.compile(r"\b(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}\b"),
        "description": "Indian Phone Number",
        "severity": "HIGH",
    },
    "PHONE_US": {
        "regex": re.compile(
            r"\b(?:\+1[\s-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}\b"
        ),
        "description": "US Phone Number",
        "severity": "HIGH",
    },
    "SSN": {
        "regex": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
        "description": "US Social Security Number",
        "severity": "CRITICAL",
    },
    "PAN_CARD": {
        "regex": re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"),
        "description": "Indian PAN Card Number",
        "severity": "CRITICAL",
    },
}

# ─── High-Risk Applications (GenAI / Unauthorized Destinations) ──────────────
HIGH_RISK_APPS = [
    "chatgpt", "claude", "gemini", "bard", "copilot",
    "perplexity", "poe", "character.ai", "huggingface",
    "openai", "anthropic", "deepseek",
    "pastebin", "hastebin", "gist",
]

# ─── Severity Levels ─────────────────────────────────────────────────────────
SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}

# ─── NLP Entity Labels to Track ──────────────────────────────────────────────
NLP_ENTITY_LABELS = {"PERSON", "ORG", "GPE"}
NLP_SEVERITY_MAP = {
    "PERSON": "HIGH",
    "ORG": "MEDIUM",
    "GPE": "MEDIUM",
}

# ─── UI Color Scheme (BMW CI2020 Inspired) ───────────────────────────────────
# Showroom rhythm: deep dark hero surfaces + clean white content areas
# BMW Blue (#1c69d4) used ONLY for interactive elements — never decoratively
COLORS = {
    # Base — Dark showroom surfaces
    "bg_primary": "#000000",        # Pure black — hero/showroom darkness
    "bg_secondary": "#111111",      # Near-black panel surfaces
    "bg_tertiary": "#1a1a1a",       # Elevated dark surface
    "bg_card": "#0d0d0d",           # Card on dark — barely lifted

    # White content surfaces (for contrast rhythm)
    "bg_white": "#ffffff",          # Pure white content sections
    "bg_light": "#f5f5f5",          # Light gray surface

    # BMW Blue — Interactive accent ONLY
    "accent_blue": "#1c69d4",       # BMW signature blue — links, focus, CTAs
    "accent_focus": "#0653b6",      # BMW focus blue — keyboard/active states

    # Text — Near Black on light, White on dark
    "text_primary": "#ffffff",      # Primary text on dark surfaces
    "text_dark": "#262626",         # Primary text on light surfaces
    "text_secondary": "#757575",    # Meta gray — secondary info, metadata
    "text_muted": "#bbbbbb",        # Silver — tertiary, muted elements

    # Severity Colors — Angular, industrial
    "severity_critical": "#d4001a",  # BMW Motorsport red
    "severity_high": "#e87722",      # BMW warning amber
    "severity_medium": "#f0c808",    # Industrial yellow
    "severity_low": "#4a9b4a",       # Subdued operational green

    # Status
    "status_active": "#4a9b4a",      # Operational green
    "status_inactive": "#d4001a",    # Motorsport red
    "status_warning": "#f0c808",     # Industrial yellow

    # Borders — Angular, minimal
    "border": "#2a2a2a",             # Subtle dark border
    "border_light": "#e0e0e0",       # Light surface border
    "border_hover": "#1c69d4",       # BMW Blue on hover

    # Sidebar — Darkest surface
    "sidebar_bg": "#080808",
    "sidebar_active": "#1c69d4",     # BMW Blue active state
    "sidebar_hover": "#151515",
}

# ─── BMW Typography System ────────────────────────────────────────────────────
# BMWTypeNextLatin fallback stack: Helvetica, Arial, system sans-serif
# Weight extremes: 300 (display), 400 (body), 700 (buttons), 900 (nav)
# Tight line-heights throughout: 1.15–1.30 — compressed, German-engineered
FONTS = {
    "family": "Helvetica",           # BMWTypeNextLatin fallback
    "family_fallback": "Arial",      # Secondary fallback
    "family_mono": "Consolas",       # Monospace for data
    "size_display": 36,              # Hero display (scaled from 60px for desktop)
    "size_heading": 24,              # Section headings
    "size_nav": 14,                  # Navigation emphasis
    "size_body": 14,                 # Standard body text
    "size_button": 14,               # Button text
    "size_small": 12,                # Small labels
    "size_tiny": 11,                 # Metadata, timestamps
    "size_micro": 9,                 # Section headers, uppercase labels
}

# ─── BMW Design Constants ─────────────────────────────────────────────────────
BORDER_RADIUS = 0  # ZERO — angular, sharp-cornered, non-negotiable

# ─── Clipboard Monitor Settings ──────────────────────────────────────────────
CLIPBOARD_POLL_INTERVAL = 0.5  # seconds
GUI_POLL_INTERVAL = 500  # milliseconds

# ─── Luhn Algorithm for Credit Card Validation ──────────────────────────────
def luhn_check(card_number: str) -> bool:
    """Validate a credit card number using the Luhn algorithm."""
    digits = [int(d) for d in card_number if d.isdigit()]
    if len(digits) < 13 or len(digits) > 16:
        return False
    checksum = 0
    reverse_digits = digits[::-1]
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0
