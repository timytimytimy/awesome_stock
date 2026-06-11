from __future__ import annotations

from typing import Any


def lifecycle_audit(event: str, payload: dict[str, Any], runtime: Any) -> None:
    subject = str(payload.get("task_id") or payload.get("artifact_id") or payload.get("handoff_id") or runtime.run_id)
    runtime.store.audit(runtime.run_id, "hook_event", subject, event, "lifecycle hook observed event", payload)


def auto_dashboard(event: str, payload: dict[str, Any], runtime: Any) -> None:
    path = runtime.render_dashboard()
    runtime.store.audit(runtime.run_id, "hook", "auto_dashboard", "rendered", "dashboard rendered by hook", {"event": event, "path": str(path)})


def final_report_export(event: str, payload: dict[str, Any], runtime: Any) -> None:
    if hasattr(runtime, "compile_report"):
        path = runtime.compile_report()
        runtime.store.audit(runtime.run_id, "hook", "final_report_export", "compiled", "final report compiled by hook", {"event": event, "path": str(path)})
