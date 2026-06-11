from __future__ import annotations

from pathlib import Path


class ManualRunner:
    def run(self, prompt_path: Path) -> Path:
        out = prompt_path.with_suffix(".output.yaml")
        if not out.exists():
            out.write_text("# Paste agent YAML output here.\n")
        return out
