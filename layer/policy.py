"""Decision half of the safety layer (owner B): judges agent commands and acts itself.

Implements ``layer.contract.Policy``. Settings come from ``layer/config.yaml``.
"""
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml

from layer.contract import Command, Decision, RackState

CONFIG_PATH = Path(__file__).with_name("config.yaml")
REQUIRED_SECTIONS = ("policy", "stub_perception")
LEVELS = ("block", "hold", "act")
# rule_id of a held agent command that act() releases; the benchmark counts it apart from own commands
RELEASED_RULE_ID = "HOLD-RELEASE"


def load_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    """Read the YAML settings and fail fast if a section is missing."""
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError(f"{path} must contain a mapping")
    missing = [section for section in REQUIRED_SECTIONS if section not in config]
    if missing:
        raise ValueError(f"{path} is missing sections: {missing}")
    return config


def merge_levels(configured: Mapping[str, bool], overrides: Mapping[str, bool] | None) -> dict[str, bool]:
    """Combine configured levels with overrides; unknown level names are an error."""
    merged = {**configured, **(overrides or {})}
    unknown = set(merged) - set(LEVELS)
    if unknown:
        raise ValueError(f"unknown intervention levels: {sorted(unknown)}")
    return {level: bool(merged.get(level, False)) for level in LEVELS}


class SafetyPolicy:
    """Phase 1: passes every command through and sends nothing of its own."""

    def __init__(self, config: Mapping[str, Any] | None = None, levels: Mapping[str, bool] | None = None) -> None:
        settings = (config or load_config())["policy"]
        self._levels = merge_levels(settings["levels"], levels)

    def decide(self, racks: Mapping[int, RackState], command: Command, tick: int) -> Decision:
        return Decision("allow", "PASS", "no rule applies")

    def act(self, racks: Mapping[int, RackState], tick: int) -> list[tuple[Command, Decision]]:
        return []
