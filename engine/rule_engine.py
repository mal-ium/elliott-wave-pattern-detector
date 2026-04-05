"""Rule engine — loads and queries Elliott Wave rules from JSON files."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from pydantic import BaseModel

from config import RULES_DIR

logger = logging.getLogger(__name__)


class Rule(BaseModel):
    """A single rule or guideline from the JSON rule files."""

    id: str
    rule_type: str  # "rule" or "guideline"
    wave_type: str | None = None
    title: str
    condition: str
    constraint: str
    detail: str | None = None
    source_chapter: str = ""
    source_page: int | None = None


class RuleEngine:
    """Loads, indexes, and queries Elliott Wave rules."""

    def __init__(self, rules_dir: Path = RULES_DIR) -> None:
        self._rules: list[Rule] = []
        self._by_wave_type: dict[str, list[Rule]] = {}
        self._by_rule_type: dict[str, list[Rule]] = {}
        self._load_all(rules_dir)

    def _load_all(self, rules_dir: Path) -> None:
        """Load all chapter JSON files and build indexes."""
        json_files = sorted(rules_dir.glob("chapter*_rules.json"))
        if not json_files:
            logger.warning("No chapter rule files found in %s", rules_dir)
            return

        for path in json_files:
            self._load_file(path)

        # Also load Appendix if present
        appendix = rules_dir / "Appendix_rules.json"
        if appendix.exists():
            self._load_file(appendix)

        self._build_indexes()
        logger.info(
            "Loaded %d rules (%d hard rules, %d guidelines)",
            len(self._rules),
            len(self._by_rule_type.get("rule", [])),
            len(self._by_rule_type.get("guideline", [])),
        )

    def _load_file(self, path: Path) -> None:
        with open(path) as f:
            data = json.load(f)

        chapter = data.get("chapter", "")
        for entry in data.get("rules", []):
            source = entry.get("source", {})
            rule = Rule(
                id=entry["id"],
                rule_type=entry.get("rule_type", "rule"),
                wave_type=entry.get("wave_type"),
                title=entry.get("title", ""),
                condition=entry.get("condition", ""),
                constraint=entry.get("constraint", ""),
                detail=entry.get("detail"),
                source_chapter=source.get("chapter", chapter),
                source_page=source.get("page"),
            )
            self._rules.append(rule)

    def _build_indexes(self) -> None:
        self._by_wave_type.clear()
        self._by_rule_type.clear()
        for rule in self._rules:
            # Index by wave_type
            wt = rule.wave_type or "__general__"
            self._by_wave_type.setdefault(wt, []).append(rule)
            # Index by rule_type
            self._by_rule_type.setdefault(rule.rule_type, []).append(rule)

    @property
    def all_rules(self) -> list[Rule]:
        return list(self._rules)

    @property
    def hard_rules(self) -> list[Rule]:
        return self._by_rule_type.get("rule", [])

    @property
    def guidelines(self) -> list[Rule]:
        return self._by_rule_type.get("guideline", [])

    def get_rules_for(
        self,
        wave_type: str,
        include_general: bool = True,
        hard_only: bool = False,
    ) -> list[Rule]:
        """
        Get rules applicable to a specific wave type.

        Args:
            wave_type: e.g. "impulse", "zigzag", "flat", "triangle", "motive", "corrective"
            include_general: Also include rules with no specific wave_type.
            hard_only: Only return rules (not guidelines).

        Returns:
            Filtered list of Rule objects.
        """
        results = list(self._by_wave_type.get(wave_type, []))
        if include_general:
            results.extend(self._by_wave_type.get("__general__", []))

        if hard_only:
            results = [r for r in results if r.rule_type == "rule"]

        return results

    def get_rule_by_id(self, rule_id: str) -> Rule | None:
        for r in self._rules:
            if r.id == rule_id:
                return r
        return None
