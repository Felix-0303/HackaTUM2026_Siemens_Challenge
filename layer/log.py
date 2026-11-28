
"""Append one safe, machine-readable record per proxy decision."""

import json
from collections import deque
from datetime import UTC, datetime
from pathlib import Path

from .contract import Command, Decision
from .perception_config import RECENT_DECISION_LIMIT


class DecisionLog:
    def __init__(self, path: Path):
        self.path = path
        self.recent = deque(maxlen=RECENT_DECISION_LIMIT)

    def record(
        self,
        *,
        tick: int | None,
        source: str,
        command: Command | None,
        decision: Decision,
        latency_ms: float,
    ) -> None:
        entry = {
            "timestamp": datetime.now(UTC).isoformat(),
            "tick": tick,
            "source": source,
            "command": {"name": command.name, "value": command.value} if command else None,
            "action": decision.action,
            "rule_id": decision.rule_id,
            "reason": decision.reason,
            "latency_ms": round(latency_ms, 3),
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8", newline="\n") as target:
            target.write(json.dumps(entry, allow_nan=False) + "\n")
        self.recent.append(entry)
