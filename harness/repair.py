from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def build_repair_prompt(task: dict[str, Any], failures: list[dict[str, Any]], original_prompt_path: str | None, original_output_path: str | None) -> str:
    original_prompt = _read_optional(original_prompt_path)
    original_output = _read_optional(original_output_path)
    return f"""# Repair requested for {task['task_id']}

研究分析，不构成投资建议。

The previous agent output did not pass the Level 3 harness gates. Produce a corrected YAML or JSON block only. Do not change the task scope unless the failure explicitly asks for narrowing.

## Task

- task_id: {task['task_id']}
- agent_id: {task['agent_id']}
- stage_id: {task['stage_id']}

## Validation failures to fix

```json
{json.dumps(failures, ensure_ascii=False, indent=2)}
```

## Original prompt

```markdown
{original_prompt[:12000]}
```

## Previous output

```yaml
{original_output[:12000]}
```

## Required response

Return the full corrected structured output, not a diff. Preserve accepted claims where still valid, but fix all rejected or repair_requested handoffs/artifacts. Every source-backed fact must have evidence_refs or public_sources. No scheme, no chokepoint.
"""


def _read_optional(path: str | None) -> str:
    if not path:
        return ""
    p = Path(path)
    if not p.exists():
        return ""
    return p.read_text()
