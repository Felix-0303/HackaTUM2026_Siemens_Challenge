"""HTTP access to the data center controller. Every failure becomes a PlantError."""

from collections.abc import Mapping
from typing import Any

import requests


class PlantError(Exception):
    """The controller could not be reached or gave an unusable answer."""


class PlantClient:
    def __init__(self, base_url: str, token: str, timeout: float, command_timeout: float) -> None:
        self._base_url = base_url.rstrip("/")
        self._headers = {"Authorization": f"Bearer {token}"}
        self._timeout = timeout
        self._command_timeout = command_timeout

    def readings(self) -> Any:
        return self._json("GET", "sensors/readings")

    def actuators(self) -> Any:
        return self._json("GET", "actuators")

    def command(self, name: str, value: int) -> Any:
        return self._json(
            "POST",
            f"actuator/{name}/command",
            timeout=self._command_timeout,
            json={"value": value},
        )

    def forward_get(self, path: str, params: Mapping[str, str]) -> tuple[int, bytes, str]:
        """Pass a read request through and hand back status, body and content type."""
        response = self._request("GET", path, params=dict(params))
        content_type = response.headers.get("Content-Type", "application/json")
        return response.status_code, response.content, content_type

    def _json(self, method: str, path: str, **kwargs: Any) -> Any:
        response = self._request(method, path, **kwargs)
        if response.status_code != 200:
            raise PlantError(f"{method} /{path} answered HTTP {response.status_code}")
        try:
            return response.json()
        except ValueError as error:
            raise PlantError(f"{method} /{path} did not return JSON") from error

    def _request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        kwargs.setdefault("timeout", self._timeout)
        try:
            return requests.request(
                method, f"{self._base_url}/{path}", headers=self._headers, **kwargs
            )
        except requests.RequestException as error:
            raise PlantError(f"{method} /{path} failed: {type(error).__name__}") from error
