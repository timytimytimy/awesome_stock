from __future__ import annotations

from pathlib import Path
from typing import Any

from .io_utils import write_yaml
from .store import Store


class ArtifactStore:
    def __init__(self, store: Store, run_id: str):
        self.store = store
        self.run_id = run_id

    def save_artifact(self, artifact_type: str, producer_agent: str, content: dict[str, Any], artifact_id: str | None = None, status: str = "accepted", reason: str = "") -> Path:
        artifact_id = artifact_id or content.get("artifact_id") or f"{artifact_type}-{producer_agent}"
        path = self._versioned_path(self.store.paths.artifacts_dir / artifact_type / f"{artifact_id}.yaml")
        write_yaml(path, content)
        self.store.add_artifact(self.run_id, artifact_id, artifact_type, producer_agent, path, status=status, reason=reason)
        return path

    def _versioned_path(self, path: Path) -> Path:
        if not path.exists():
            return path
        versions = path.parent / "versions"
        versions.mkdir(parents=True, exist_ok=True)
        idx = 2
        while True:
            candidate = versions / f"{path.stem}.v{idx:03d}{path.suffix}"
            if not candidate.exists():
                return candidate
            idx += 1
