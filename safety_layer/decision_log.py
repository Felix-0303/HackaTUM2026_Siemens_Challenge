"""Append-only log: one JSON line per decision, with the evidence behind it."""

import json
import logging
import threading
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class DecisionLog:
    def __init__(self, path: Path) -> None:
        self._path = Path(path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def write(self, record: Mapping[str, Any]) -> None:
        """A full disk must not stop safety decisions, so write errors are only reported."""
        entry = {"timestamp": datetime.now(timezone.utc).isoformat(), **record}
        try:
            with self._lock, self._path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(entry) + "\n")
        except OSError:
            logger.exception("could not write to decision log %s", self._path)
