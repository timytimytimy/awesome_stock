from __future__ import annotations

import shutil
from pathlib import Path


class FixtureRunner:
    """Runner that maps task prompt filenames to fixture YAML files.

    Fixture directory layout:
      fixtures/full_debate/stage_0_orchestration__agent_1.yaml
      fixtures/full_debate/stage_1_hotspot_scheme__agent_3.yaml
    """

    def __init__(self, fixture_dir: Path):
        self.fixture_dir = fixture_dir

    def run(self, prompt_path: Path) -> Path:
        task_id = prompt_path.stem
        source = self.fixture_dir / f"{task_id}.yaml"
        if not source.exists():
            raise FileNotFoundError(f"missing fixture for task {task_id}: {source}")
        out = prompt_path.with_suffix(".fixture-output.yaml")
        shutil.copyfile(source, out)
        return out
