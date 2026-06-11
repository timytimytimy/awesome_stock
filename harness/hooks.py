from __future__ import annotations

import importlib
from dataclasses import dataclass
from typing import Any, Protocol

from .io_utils import read_yaml


class HookHandler(Protocol):
    def __call__(self, event: str, payload: dict[str, Any], runtime: Any) -> None: ...


@dataclass
class HookSpec:
    name: str
    handler: str
    events: list[str]
    enabled: bool = True


class HookManager:
    def __init__(self, runtime: Any):
        self.runtime = runtime
        self.specs = self._load_specs()

    def emit(self, event: str, payload: dict[str, Any] | None = None) -> None:
        payload = payload or {}
        for spec in self.specs:
            if not spec.enabled or event not in spec.events:
                continue
            try:
                self._load_handler(spec.handler)(event, payload, self.runtime)
            except Exception as exc:  # noqa: BLE001 - hooks must not crash the research run.
                self.runtime.store.audit(
                    self.runtime.run_id,
                    "hook",
                    spec.name,
                    "failed",
                    str(exc),
                    {"event": event, "handler": spec.handler},
                )

    def _load_specs(self) -> list[HookSpec]:
        config = read_yaml(self.runtime.paths.skill_root / "harness/configs/hooks.yaml")
        specs = []
        for item in config.get("hooks", []):
            specs.append(
                HookSpec(
                    name=str(item.get("name") or item.get("handler") or "hook"),
                    handler=str(item.get("handler") or ""),
                    events=list(item.get("events") or []),
                    enabled=bool(item.get("enabled", True)),
                )
            )
        return [spec for spec in specs if spec.handler and spec.events]

    def _load_handler(self, dotted: str) -> HookHandler:
        module_name, func_name = dotted.rsplit(".", 1)
        module = importlib.import_module(module_name)
        return getattr(module, func_name)
