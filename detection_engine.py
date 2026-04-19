"""
SecureNode Detection Engine
============================
Hybrid detection engine combining Regex pattern matching with
spaCy NLP Named Entity Recognition (NER). Implements Graceful
Degradation — falls back to Regex-Only mode if spaCy is unavailable.
"""

from dataclasses import dataclass, field
from typing import List
import logging

from config import PATTERNS, NLP_ENTITY_LABELS, NLP_SEVERITY_MAP, luhn_check

logger = logging.getLogger("SecureNode.Detection")


@dataclass
class Detection:
    """Represents a single sensitive data detection."""
    category: str          # e.g., "AADHAAR", "CREDIT_CARD", "PERSON"
    matched_text: str      # The matched substring
    confidence: float      # 0.0–1.0 (regex=1.0, NLP=model score)
    detector: str          # "regex" or "nlp"
    severity: str = "MEDIUM"
    description: str = ""


class PatternDetector:
    """Pure regex-based PII pattern detector."""

    def scan(self, text: str) -> List[Detection]:
        """Scan text against all configured regex patterns."""
        detections: List[Detection] = []
        if not text or not text.strip():
            return detections

        for category, info in PATTERNS.items():
            matches = info["regex"].findall(text)
            for match in matches:
                matched_str = match if isinstance(match, str) else match[0]

                # Extra validation for credit cards (Luhn check)
                if category == "CREDIT_CARD":
                    clean = "".join(c for c in matched_str if c.isdigit())
                    if not luhn_check(clean):
                        continue

                detections.append(Detection(
                    category=category,
                    matched_text=matched_str.strip(),
                    confidence=1.0,
                    detector="regex",
                    severity=info["severity"],
                    description=info["description"],
                ))
        return detections


class NLPDetector:
    """spaCy-powered Named Entity Recognition detector."""

    def __init__(self):
        self.nlp = None
        self.available = False
        try:
            import spacy
            self.nlp = spacy.load("en_core_web_sm")
            self.available = True
            logger.info("[OK] spaCy NLP engine loaded (en_core_web_sm)")
        except ImportError:
            logger.warning("[WARN] spaCy not installed -- NLP detection disabled")
        except OSError:
            logger.warning("[WARN] spaCy model 'en_core_web_sm' not found -- NLP detection disabled")

    def detect_entities(self, text: str) -> List[Detection]:
        """Extract PII-relevant named entities from text."""
        detections: List[Detection] = []
        if not self.available or not text or not text.strip():
            return detections

        doc = self.nlp(text)
        for ent in doc.ents:
            if ent.label_ in NLP_ENTITY_LABELS:
                detections.append(Detection(
                    category=ent.label_,
                    matched_text=ent.text,
                    confidence=round(ent.kb_id_ and 0.85 or 0.80, 2),
                    detector="nlp",
                    severity=NLP_SEVERITY_MAP.get(ent.label_, "MEDIUM"),
                    description=f"Named Entity: {ent.label_}",
                ))
        return detections


class HybridEngine:
    """
    Combined detection engine using both Regex and NLP.
    Automatically degrades to Regex-Only if NLP is unavailable.
    """

    def __init__(self):
        self.pattern_detector = PatternDetector()
        self.nlp_detector = NLPDetector()
        self.mode = "Hybrid (Regex + NLP)" if self.nlp_detector.available else "Regex-Only"
        logger.info(f"[ENGINE] Detection engine initialized in {self.mode} mode")

    @property
    def nlp_available(self) -> bool:
        return self.nlp_detector.available

    def analyze(self, text: str) -> List[Detection]:
        """
        Run full analysis pipeline on text.
        Returns deduplicated list of all detections.
        """
        if not text or not text.strip():
            return []

        # Phase 1: Fast regex scan (always available)
        detections = self.pattern_detector.scan(text)

        # Phase 2: NLP entity extraction (if available)
        if self.nlp_detector.available:
            nlp_detections = self.nlp_detector.detect_entities(text)
            # Deduplicate: skip NLP detections whose matched text
            # is already covered by a regex detection
            existing_texts = {d.matched_text.lower() for d in detections}
            for nd in nlp_detections:
                if nd.matched_text.lower() not in existing_texts:
                    detections.append(nd)
                    existing_texts.add(nd.matched_text.lower())

        return detections
