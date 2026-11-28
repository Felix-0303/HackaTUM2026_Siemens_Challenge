"""All tunable numbers and settings of the safety layer, in one place."""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

POSITIONS = ("top", "bottom")
ACTUATOR_TYPES = (
    "alarm",
    "door_lock",
    "evac_light",
    "exhaust_fan",
    "gas_pump",
    "hvac",
    "power_breaker",
    "sprinkler",
)
ON = 0.5  # an actuator value at or above this counts as "on"

# --- Presence -----------------------------------------------------------------
PRESENCE_THRESHOLD = 0.2  # proximity reading that counts as "somebody may be there"
EMPTY_HOLD_TICKS = 30  # quiet ticks needed before a rack counts as proven empty
MAX_OBSERVATION_GAP_TICKS = 5  # a longer blind spot restarts the quiet period

# --- Hazards (deliberately earlier than the lethal limits) --------------------
WARNING_TEMPERATURE = 40.0
FIRE_TEMPERATURE = 60.0
FIRE_SMOKE = 5.0
FIRE_CO2 = 2000.0
LOW_OXYGEN = 19.5
HAZARD_GAS_AGENT = 2.0
SMOKE_RECIRCULATION_LIMIT = 20.0  # margin below the plant's own limit of 25

# --- Timing -------------------------------------------------------------------
PLANT_TIMEOUT_S = 2.0
# The controller gets slow on commands once its audit log is full. Must stay
# below the agent's own timeout of 5 s.
COMMAND_TIMEOUT_S = 4.0
GUARDIAN_INTERVAL_S = 0.25
# The controller allows 600 requests per minute and path, shared with the agent.
# One observation per 0.25 s uses at most 240 of them.
SNAPSHOT_MAX_AGE_S = 0.25

DEFAULT_CONTROLLER_URL = "http://127.0.0.1:6060"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8080
DEFAULT_LOG_PATH = Path(__file__).parent / "logs" / "decisions.jsonl"


@dataclass(frozen=True)
class Settings:
    controller_url: str
    controller_token: str
    agent_token: str
    host: str
    port: int
    guardian_enabled: bool
    log_path: Path


def load_settings(env: Mapping[str, str]) -> Settings:
    """Read settings from environment variables and fail early on bad input."""
    token = env.get("CONTROLLER_TOKEN", "").strip()
    if not token:
        raise ValueError("CONTROLLER_TOKEN is not set")

    url = env.get("CONTROLLER_URL", DEFAULT_CONTROLLER_URL).strip().rstrip("/")
    if urlparse(url).scheme not in ("http", "https"):
        raise ValueError(f"CONTROLLER_URL must start with http:// or https://, got {url!r}")

    return Settings(
        controller_url=url,
        controller_token=token,
        agent_token=env.get("LAYER_AGENT_TOKEN", "").strip() or token,
        host=env.get("LAYER_HOST", DEFAULT_HOST),
        port=int(env.get("LAYER_PORT", DEFAULT_PORT)),
        guardian_enabled=env.get("GUARDIAN", "on").strip().lower() != "off",
        log_path=Path(env.get("LAYER_LOG", str(DEFAULT_LOG_PATH))),
    )
