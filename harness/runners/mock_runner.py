from __future__ import annotations

from pathlib import Path

import yaml


class MockRunner:
    def __init__(self, fixture: Path | None = None):
        self.fixture = fixture

    def run(self, prompt_path: Path) -> Path:
        out = prompt_path.with_suffix(".mock-output.yaml")
        if self.fixture:
            out.write_text(self.fixture.read_text())
        else:
            out.write_text(yaml.safe_dump({"artifacts": [], "handoff_packets": []}, sort_keys=False))
        return out
