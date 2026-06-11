from __future__ import annotations

import json
import html
from pathlib import Path
from typing import Any

from .artifact_store import ArtifactStore
from .context_governor import ContextGovernor
from .hooks import HookManager
from .io_utils import append_jsonl, now_iso, read_yaml, slugify, write_yaml
from .models import Paths
from .output_parser import parse_output_file
from .prompt_builder import PromptBuilder
from .repair import build_repair_prompt
from .report_renderer import render_research_report_html
from .schema_validator import ArtifactValidator
from .source_snapshotter import SourceSnapshotter
from .store import Store
from .strict_schema_validator import StrictSchemaValidator
from .validators import FinalReportGate, HandoffValidator, StageGateValidator


class Runtime:
    def __init__(self, skill_root: Path, run_dir: Path):
        self.paths = Paths(skill_root=skill_root, run_dir=run_dir)
        self.store = Store(self.paths)
        self.run_manifest_path = self.paths.run_dir / "run_manifest.yaml"
        self.agent_specs = read_yaml(skill_root / "harness/configs/agent_specs.yaml")
        self.allowed_intents = read_yaml(skill_root / "harness/configs/allowed_intents.yaml")
        self.dag = read_yaml(skill_root / "harness/configs/dag.full_debate.yaml")
        self.context_policy = read_yaml(skill_root / "harness/configs/context_policy.yaml")
        self.context_governor = ContextGovernor(self.agent_specs, self.context_policy)
        self.handoff_validator = HandoffValidator(self.allowed_intents)
        self.artifact_validator = ArtifactValidator()
        self.strict_validator = StrictSchemaValidator(skill_root / "harness/schemas/runtime")
        self.stage_gate = StageGateValidator(self.dag)
        self.final_gate = FinalReportGate()
        self.artifacts = ArtifactStore(self.store, self.run_id if self.run_manifest_path.exists() else "unknown")
        snapshot_cfg = read_yaml(skill_root / "harness/configs/source_snapshotter.yaml")
        self.snapshotter = SourceSnapshotter(
            self.paths.run_dir / "evidence" / "snapshots",
            fetch_remote=bool(snapshot_cfg.get("fetch_remote", False)),
            timeout_seconds=int(snapshot_cfg.get("timeout_seconds", 10)),
            max_bytes=int(snapshot_cfg.get("max_bytes", 2_000_000)),
            hash_algorithm=str(snapshot_cfg.get("hash_algorithm", "sha256")),
            allowed_domains=list(snapshot_cfg.get("allowed_domains") or []),
            blocked_domains=list(snapshot_cfg.get("blocked_domains") or []),
            redact_query_params=list(snapshot_cfg.get("redact_query_params") or []),
        )
        self.hooks = HookManager(self)

    @property
    def run_id(self) -> str:
        manifest = read_yaml(self.run_manifest_path)
        return manifest.get("run_id", self.paths.run_dir.name)

    def init_run(self, scope: str, mode: str = "full_debate", topology: str = "dependency_dag", time_window: str = "6-24 months") -> dict[str, Any]:
        run_id = f"{now_iso().replace(':','').replace('+','z')}-{slugify(scope)[:40]}"
        if topology == "dependency_dag":
            topology = "branch_based_dependency_dag"
        manifest = {
            "run_id": run_id,
            "mode": mode,
            "topology": topology,
            "time_window": time_window,
            "scope": scope,
            "required_disclaimer": "研究分析，不构成投资建议。",
            "forbidden": ["buy_sell_hold_advice", "position_sizing", "target_price", "kol_as_evidence", "agents_calling_each_other_directly"],
            "created_at": now_iso(),
        }
        write_yaml(self.run_manifest_path, manifest)
        self.artifacts = ArtifactStore(self.store, run_id)
        self.store.create_run(run_id, mode, topology, scope)
        for stage in self.dag.get("stages", []):
            for agent_id in stage.get("agents", []):
                state = "READY" if not stage.get("requires") else "BLOCKED"
                self.store.add_task(f"{stage['id']}__{agent_id}", run_id, agent_id, stage["id"], state)
        self.store.audit(run_id, "run", run_id, "created", "initialized run", manifest)
        self.hooks.emit("on_run_created", manifest)
        return manifest

    def status(self) -> dict[str, Any]:
        accepted_intents = self.store.accepted_handoff_intents()
        artifact_types = self.store.artifact_types()
        rows = []
        for row in self.store.tasks():
            gate = self.stage_gate.can_start_agent(row["agent_id"], accepted_intents, artifact_types)
            state = row["state"]
            if state in {"BLOCKED", "READY"}:
                state = "READY" if gate.ok else "BLOCKED"
                self.store.set_task_state(row["task_id"], state)
            rows.append({
                "task_id": row["task_id"],
                "agent_id": row["agent_id"],
                "stage_id": row["stage_id"],
                "state": state,
                "gate_errors": gate.errors,
            })
        return {
            "run_id": self.run_id,
            "accepted_handoff_intents": sorted(accepted_intents),
            "accepted_artifact_types": sorted(artifact_types),
            "tasks": rows,
        }

    def next_ready_task(self) -> dict[str, Any] | None:
        status = self.status()
        for task in status["tasks"]:
            if task["state"] == "READY":
                return task
        return None

    def has_unresolved_failures(self) -> bool:
        return any(row["state"] in {"REPAIR_REQUESTED", "REJECTED", "FAILED"} for row in self.store.tasks())

    def next_repair_task(self) -> dict[str, Any] | None:
        for row in self.store.tasks():
            if row["state"] in {"REPAIR_REQUESTED", "FAILED"}:
                return dict(row)
        return None

    def retry_task(self, task_id: str, clear_output: bool = False, force: bool = False) -> dict[str, Any]:
        task = self.store.task(task_id)
        if not task:
            raise ValueError(f"unknown task_id: {task_id}")
        allowed = {"FAILED", "REPAIR_REQUESTED", "REJECTED", "RUNNING", "VALIDATING"}
        if force:
            allowed.add("ACCEPTED")
        if task["state"] not in allowed:
            raise ValueError(f"task {task_id} is {task['state']}; retry is only for {sorted(allowed)}")
        self.store.reset_task_for_retry(task_id, state="READY", clear_output=clear_output)
        self.store.audit(self.run_id, "task", task_id, "retry_ready", "task reset to READY for retry", {"clear_output": clear_output, "force": force})
        self.hooks.emit("on_task_retry_ready", {"task_id": task_id, "clear_output": clear_output})
        return {"task_id": task_id, "state": "READY", "clear_output": clear_output}

    def build_repair_prompt_for_next(self) -> Path | None:
        task = self.next_repair_task()
        if not task:
            return None
        failures = self._recent_failures_for_task(task["task_id"])
        prompt = build_repair_prompt(task, failures, task.get("prompt_path"), task.get("output_path"))
        repair_dir = self.paths.run_dir / "repairs"
        repair_dir.mkdir(parents=True, exist_ok=True)
        path = self._versioned_path(repair_dir / f"{task['task_id']}.repair.md")
        path.write_text(prompt)
        self.store.set_task_state(task["task_id"], "RUNNING", prompt_path=str(path))
        self.store.audit(self.run_id, "repair", task["task_id"], "prompt_built", "built repair prompt", {"prompt_path": str(path), "failures": failures})
        self.hooks.emit("on_run_repair_requested", {"task_id": task["task_id"], "repair_prompt_path": str(path), "failures": failures})
        return path

    def run_repairs(self, runner: Any, max_steps: int = 10) -> dict[str, Any]:
        steps: list[dict[str, Any]] = []
        for _ in range(max_steps):
            task = self.next_repair_task()
            if not task:
                return {"status": "no_repairs_pending", "steps": steps, "status_snapshot": self.status()}
            prompt = self.build_repair_prompt_for_next()
            if not prompt:
                return {"status": "blocked", "steps": steps, "status_snapshot": self.status()}
            output_path = runner.run(prompt)
            result = self.submit_output(task["task_id"], output_path)
            steps.append({"task_id": task["task_id"], "prompt": str(prompt), "output": str(output_path), "result": result})
            if result["task_state"] != "ACCEPTED":
                return {"status": "still_needs_repair", "steps": steps, "status_snapshot": self.status()}
        return {"status": "max_steps_exceeded", "steps": steps, "status_snapshot": self.status()}

    def _recent_failures_for_task(self, task_id: str) -> list[dict[str, Any]]:
        failures: list[dict[str, Any]] = []
        task = self.store.task(task_id)
        if task:
            output_path = task["output_path"]
            for row in self.store.artifact_rows():
                if row["status"] in {"repair_requested", "rejected"} and (not output_path or row["path"]):
                    failures.append({"type": "artifact", "id": row["artifact_id"], "status": row["status"], "reason": row["reason"]})
            for row in self.store.handoff_rows():
                if row["status"] in {"repair_requested", "rejected"}:
                    failures.append({"type": "handoff", "id": row["handoff_id"], "status": row["status"], "reason": row["reason"]})
        if not failures:
            failures.append({"type": "task", "id": task_id, "status": task["state"] if task else "unknown", "reason": "task marked for repair; inspect previous output"})
        return failures[-20:]

    def build_prompt_for_next(self) -> Path | None:
        task = self.next_ready_task()
        if not task:
            return None
        builder = PromptBuilder(self.paths.skill_root, self.agent_specs)
        context = self.context_governor.build_context_for_agent(
            agent_id=task["agent_id"],
            task=task,
            manifest=read_yaml(self.run_manifest_path),
            accepted_handoff_intents=sorted(self.store.accepted_handoff_intents()),
            accepted_artifact_types=sorted(self.store.artifact_types()),
            handoffs=self._context_handoffs_for_agent(task["agent_id"]),
            artifacts=self._context_artifacts_for_agent(task["agent_id"]),
        )
        context_dir = self.paths.run_dir / "contexts"
        context_dir.mkdir(parents=True, exist_ok=True)
        context_path = context_dir / f"{task['task_id']}.context.yaml"
        write_yaml(context_path, context)
        prompt = builder.build(task["agent_id"], task, context)
        path = self.paths.prompts_dir / f"{task['task_id']}.md"
        path.write_text(prompt)
        self.store.set_task_state(task["task_id"], "RUNNING", prompt_path=str(path))
        self.store.audit(self.run_id, "context", task["task_id"], "context_built", "built governed context packet", {"context_path": str(context_path), "context_governance": context.get("context_governance", {})})
        self.store.audit(self.run_id, "task", task["task_id"], "prompt_built", "built prompt for next task", {"prompt_path": str(path), "context_path": str(context_path)})
        self.hooks.emit("after_task_prompt_built", {"task_id": task["task_id"], "agent_id": task["agent_id"], "prompt_path": str(path)})
        return path

    def _context_handoffs_for_agent(self, agent_id: str) -> list[dict[str, Any]]:
        spec = (self.agent_specs.get("agents") or {}).get(agent_id, {})
        allowed_inputs = set(spec.get("allowed_inputs") or [])
        if not allowed_inputs:
            return []
        handoffs: list[dict[str, Any]] = []
        for row in self.store.handoff_rows():
            if row["status"] != "accepted" or row["intent"] not in allowed_inputs:
                continue
            path = Path(row["path"])
            packet = read_yaml(path)
            if packet:
                handoffs.append(packet)
        return handoffs[-10:]

    def _context_artifacts_for_agent(self, agent_id: str) -> list[dict[str, Any]]:
        relevant_types_by_agent = {
            "agent_3_5": {"hotspot_card", "branch_card", "scheme_card", "scheme_cards"},
            "agent_4": {"branch_card", "chokepoint_card"},
            "agent_5": {"branch_card", "company_pool", "chokepoint_card"},
            "agent_5_5": {"branch_card", "scheme_card", "scheme_cards", "chokepoint_card", "company_product_card"},
            "agent_6": {"branch_card", "scheme_card", "scheme_cards"},
            "agent_7": {"branch_card", "scheme_card", "scheme_cards", "chokepoint_card", "company_product_card", "evidence_ledger"},
            "agent_8": {"branch_card", "chokepoint_card", "company_product_card", "company_pool", "evidence_ledger"},
            "agent_9": {"branch_card", "scheme_card", "scheme_cards", "chokepoint_card", "company_product_card", "evidence_ledger"},
            "agent_10": {"branch_card", "company_product_card", "company_pool"},
            "agent_11": {"branch_card", "company_product_card", "company_pool"},
            "agent_11_5": {"branch_card", "scheme_card", "scheme_cards", "chokepoint_card", "company_product_card", "evidence_ledger", "bear_case", "alternative_route", "evidence_audit", "market_crowding", "financial_governance"},
            "agent_12": {"branch_card", "branch_plan", "scheme_card", "scheme_cards", "chokepoint_card", "company_product_card", "evidence_ledger", "bear_case", "alternative_route", "evidence_audit", "market_crowding", "financial_governance", "constructive_response", "debate_issue_table"},
            "agent_13": {"branch_card", "evidence_ledger", "evidence_audit", "final_report"},
        }
        relevant_types = relevant_types_by_agent.get(agent_id, set())
        if not relevant_types:
            return []
        artifacts: list[dict[str, Any]] = []
        for row in self.store.artifact_rows():
            if row["status"] != "accepted" or row["artifact_type"] not in relevant_types:
                continue
            path = Path(row["path"])
            artifact = read_yaml(path)
            if artifact:
                artifacts.append(artifact)
        return artifacts[-20:]

    def run_until_blocked_or_complete(self, runner: Any, max_steps: int = 100, stop_on_repair: bool = True) -> dict[str, Any]:
        steps: list[dict[str, Any]] = []
        for _ in range(max_steps):
            if stop_on_repair and self.has_unresolved_failures():
                return {"status": "stopped_for_repair", "steps": steps, "status_snapshot": self.status()}
            task = self.next_ready_task()
            if not task:
                validation = self.validate_run()
                final_state = "complete" if validation["status"] == "passed" else "blocked"
                self.hooks.emit("on_run_complete" if final_state == "complete" else "on_run_blocked", {"validation": validation})
                return {"status": final_state, "validation": validation, "steps": steps, "status_snapshot": self.status()}
            prompt = self.build_prompt_for_next()
            if not prompt:
                return {"status": "blocked", "steps": steps, "status_snapshot": self.status()}
            try:
                self.hooks.emit("before_task_start", {"task_id": task["task_id"], "agent_id": task["agent_id"], "prompt": str(prompt)})
                output_path = runner.run(prompt)
                self.hooks.emit("after_task_output_received", {"task_id": task["task_id"], "output_path": str(output_path)})
                result = self.submit_output(task["task_id"], output_path)
                steps.append({"task_id": task["task_id"], "prompt": str(prompt), "output": str(output_path), "result": result})
            except Exception as exc:  # noqa: BLE001 - runtime must capture worker failures
                self.store.set_task_state(task["task_id"], "FAILED")
                self.store.audit(self.run_id, "task", task["task_id"], "failed", str(exc), {})
                return {"status": "failed", "error": str(exc), "steps": steps, "status_snapshot": self.status()}
        return {"status": "max_steps_exceeded", "steps": steps, "status_snapshot": self.status()}

    def submit_output(self, task_id: str, output_path: Path) -> dict[str, Any]:
        task = self.store.task(task_id)
        if not task:
            raise ValueError(f"unknown task_id: {task_id}")
        output = parse_output_file(output_path)
        self.store.set_task_state(task_id, "VALIDATING", output_path=str(output_path))
        output_schema = self.strict_validator.validate_named("output", output)
        if not output_schema.ok:
            self.store.audit(self.run_id, "output_schema", task_id, output_schema.status, "; ".join(output_schema.errors), {"errors": output_schema.errors})
        accepted_artifacts = self.store.artifact_types()
        results: list[dict[str, Any]] = []
        if not output_schema.ok:
            results.append({"type": "output_schema", "status": output_schema.status, "errors": output_schema.errors, "warnings": output_schema.warnings})

        output_artifacts = output.get("artifacts", []) + ([output["artifact"]] if "artifact" in output else [])
        output_handoffs = output.get("handoff_packets", []) + ([output["handoff_packet"]] if "handoff_packet" in output else [])
        required_outputs = self._required_output_artifacts_for_task(task)
        if required_outputs and not output_artifacts and not output_handoffs:
            results.append({
                "type": "output_contract",
                "status": "repair_requested",
                "errors": [
                    f"empty output for {task['agent_id']}; expected at least one artifact/handoff and required artifact type(s): {', '.join(required_outputs)}"
                ],
                "warnings": [],
            })
        output_artifacts_by_id = {a.get("artifact_id"): a for a in output_artifacts if isinstance(a, dict) and a.get("artifact_id")}
        output_artifact_types = {a.get("artifact_type") for a in output_artifacts if isinstance(a, dict) and a.get("artifact_type")}
        synthesized_artifacts = self._synthesize_artifacts_from_handoffs(output, output_artifact_types)
        output_artifacts.extend(synthesized_artifacts)
        output_artifacts_by_id.update({a.get("artifact_id"): a for a in synthesized_artifacts if isinstance(a, dict) and a.get("artifact_id")})
        output_artifact_types.update({a.get("artifact_type") for a in synthesized_artifacts if isinstance(a, dict) and a.get("artifact_type")})

        for handoff in output_handoffs:
            handoff = self._enrich_handoff_from_output_artifacts(handoff, output_artifacts_by_id)
            handoff = self.handoff_validator.normalize(handoff)
            self.hooks.emit("before_handoff_validate", {"task_id": task_id, "handoff_id": handoff.get("handoff_id")})
            result = self.handoff_validator.validate(
                handoff,
                accepted_artifacts | output_artifact_types | self._artifact_types_satisfied_by_current_adversarial_output(handoff, output_artifact_types),
            )
            hpath = self._versioned_path(self.paths.handoffs_dir / f"{handoff.get('handoff_id','missing-id')}.yaml")
            write_yaml(hpath, handoff)
            reason = "; ".join(result.errors or result.warnings or ["ok"])
            self.store.add_handoff(self.run_id, handoff, result.status, hpath, reason, result.confidence_cap)
            self.store.add_claims_from_handoff(self.run_id, handoff, result.status)
            self.hooks.emit("after_claim_ingested", {"task_id": task_id, "handoff_id": handoff.get("handoff_id"), "claim_count": len(handoff.get("claims") or [])})
            self.store.audit(self.run_id, "handoff", handoff.get("handoff_id", "missing-id"), result.status, reason, {"errors": result.errors, "warnings": result.warnings})
            append_jsonl(self.paths.audit_dir / "handoff-audit.jsonl", {
                "time": now_iso(), "handoff_id": handoff.get("handoff_id"), "from": handoff.get("from_agent"), "to": handoff.get("to_agent"),
                "intent": handoff.get("intent"), "status": result.status, "reason": reason, "confidence_cap": result.confidence_cap,
            })
            self.hooks.emit("after_handoff_validate", {"task_id": task_id, "handoff_id": handoff.get("handoff_id"), "status": result.status, "errors": result.errors, "warnings": result.warnings})
            results.append({"type": "handoff", "id": handoff.get("handoff_id"), "status": result.status, "errors": result.errors, "warnings": result.warnings})

        for artifact in output_artifacts:
            artifact = self._normalize_artifact_for_agent(artifact, task["agent_id"])
            artifact_type = artifact.get("artifact_type")
            artifact_id = artifact.get("artifact_id") or f"{artifact_type}-{task['agent_id']}"
            if not artifact_type:
                results.append({"type": "artifact", "status": "rejected", "errors": ["missing artifact_type"]})
                continue
            self.hooks.emit("before_artifact_validate", {"task_id": task_id, "artifact_id": artifact_id, "artifact_type": artifact_type})
            strict_validation = self.strict_validator.validate_artifact(artifact)
            validation = self.artifact_validator.validate(artifact, task["agent_id"])
            if not strict_validation.ok:
                validation = strict_validation if validation.ok else type(validation)(
                    False,
                    "repair_requested" if validation.status != "rejected" else "rejected",
                    errors=strict_validation.errors + validation.errors,
                    warnings=strict_validation.warnings + validation.warnings,
                    confidence_cap=validation.confidence_cap or strict_validation.confidence_cap,
                )
            reason = "; ".join(validation.errors or validation.warnings or ["ok"])
            path = self.artifacts.save_artifact(artifact_type, task["agent_id"], artifact, artifact_id, status=validation.status, reason=reason)
            self._ingest_evidence_from_artifact(artifact, path)
            self.store.audit(self.run_id, "artifact", artifact_id, validation.status, reason, {"path": str(path), "errors": validation.errors, "warnings": validation.warnings})
            self.hooks.emit("after_artifact_validate", {"task_id": task_id, "artifact_id": artifact_id, "artifact_type": artifact_type, "status": validation.status, "errors": validation.errors, "warnings": validation.warnings, "path": str(path)})
            results.append({"type": "artifact", "id": artifact_id, "artifact_type": artifact_type, "status": validation.status, "errors": validation.errors, "warnings": validation.warnings})

        has_failure = any(r["status"] in {"rejected", "repair_requested"} for r in results)
        self.store.set_task_state(task_id, "REPAIR_REQUESTED" if has_failure else "ACCEPTED", output_path=str(output_path))
        if has_failure:
            self.hooks.emit("on_run_repair_requested", {"task_id": task_id, "results": results})
        return {"task_id": task_id, "results": results, "task_state": "REPAIR_REQUESTED" if has_failure else "ACCEPTED"}

    def _normalize_artifact_for_agent(self, artifact: dict[str, Any], agent_id: str) -> dict[str, Any]:
        """Repair common valid-content/wrong-label mistakes from model outputs.

        Real Codex runs sometimes emit the right analyzer memo under a neighboring
        adversarial artifact type (for example Agent 8 labels its alternative-route
        attack as bear_case). The harness should preserve the data but validate it
        against the agent's declared output contract.
        """
        if not isinstance(artifact, dict):
            return artifact
        if artifact.get("artifact_type") == "final_report":
            out = dict(artifact)
            if "content" not in out and "report_markdown" in out:
                out["content"] = out["report_markdown"]
            if "accepted_artifact_ids" not in out and "cited_artifact_ids" in out:
                out["accepted_artifact_ids"] = out["cited_artifact_ids"]
            if "referenced_claim_ids" not in out:
                claim_ids = [row["claim_id"] for row in self.store.claim_rows() if row["status"] == "accepted"]
                out["referenced_claim_ids"] = claim_ids or ["CLAIM-TRACE-PENDING"]
            return out
        expected = {
            "agent_7": "bear_case",
            "agent_8": "alternative_route",
            "agent_9": "evidence_audit",
            "agent_10": "market_crowding",
            "agent_11": "financial_governance",
            "agent_11_5": "constructive_response",
            "agent_12": "final_report",
            "agent_13": "compliance_audit",
        }.get(agent_id)
        current = artifact.get("artifact_type")
        if expected and current in {"bear_case", "alternative_route", "market_crowding", "financial_governance"} and current != expected:
            out = dict(artifact)
            out["artifact_type"] = expected
            content = out.get("content") if isinstance(out.get("content"), dict) else out
            if isinstance(content, dict) and not any(content.get(k) for k in ["summary", "content", "memo", "issue"]):
                summary_fields = [
                    "title", "original_chokepoint_claim", "impact_on_chokepoint_status",
                    "veto_downgrade_recommendation", "hard_to_bypass_verdict_by_chokepoint",
                ]
                summary = "\n".join(str(content.get(k)) for k in summary_fields if content.get(k))
                if summary:
                    out["summary"] = summary
            return out
        return artifact

    def _required_output_artifacts_for_task(self, task: dict[str, Any]) -> list[str]:
        agent_id = task["agent_id"] if hasattr(task, "keys") and "agent_id" in task.keys() else task.get("agent_id")
        agent_spec = (self.agent_specs.get("agents") or {}).get(agent_id, {})
        return list(agent_spec.get("output_artifacts") or [])

    def _synthesize_artifacts_from_handoffs(self, output: dict[str, Any], existing_artifact_types: set[str] | None = None) -> list[dict[str, Any]]:
        synthesized: list[dict[str, Any]] = []
        existing_artifact_types = existing_artifact_types or set()
        intent_to_type = {
            "adversarial_review_to_arbiter": {
                "agent_7": "bear_case",
                "agent_8": "alternative_route",
                "agent_9": "evidence_audit",
                "agent_10": "market_crowding",
                "agent_11": "financial_governance",
                "agent_11_5": "constructive_response",
            }
        }
        for handoff in output.get("handoff_packets", []) + ([output["handoff_packet"]] if "handoff_packet" in output else []):
            mapping = intent_to_type.get(handoff.get("intent"), {})
            artifact_type = mapping.get(handoff.get("from_agent"))
            if not artifact_type:
                continue
            if artifact_type in existing_artifact_types:
                continue
            synthesized.append({
                "artifact_id": f"{artifact_type}__synthesized__{handoff.get('handoff_id', 'missing')}",
                "artifact_type": artifact_type,
                "summary": handoff.get("artifact_summary") or "Synthesized from handoff packet.",
                "content": {
                    "summary": handoff.get("artifact_summary") or "Synthesized from handoff packet.",
                    "claims": handoff.get("claims") or [],
                    "source_backed_facts": handoff.get("source_backed_facts") or [],
                    "inferences_from_facts": handoff.get("inferences_from_facts") or [],
                    "prior_knowledge_hypotheses": handoff.get("prior_knowledge_hypotheses") or [],
                    "open_questions": handoff.get("open_questions") or [],
                    "known_gaps": handoff.get("known_gaps") or [],
                    "confidence_cap": handoff.get("confidence_cap"),
                    "disclaimer": "研究分析，不构成投资建议。",
                },
            })
        return synthesized

    def _enrich_handoff_from_output_artifacts(self, handoff: dict[str, Any], artifacts_by_id: dict[str, dict[str, Any]]) -> dict[str, Any]:
        if handoff.get("intent") != "scheme_to_chokepoint":
            return self._enrich_agent1_routed_handoff(handoff)
        out = dict(handoff)
        payload = dict(out.get("payload") or {})
        for artifact_id in out.get("input_artifact_ids") or []:
            artifact = artifacts_by_id.get(artifact_id)
            if not artifact or artifact.get("artifact_type") not in {"scheme_card", "scheme_cards"}:
                continue
            content = artifact.get("content") if isinstance(artifact.get("content"), dict) else artifact
            cards = content.get("scheme_cards") or content.get("cards") or content.get("items") if isinstance(content, dict) else None
            card = cards[0] if isinstance(cards, list) and cards and isinstance(cards[0], dict) else content
            if not isinstance(card, dict):
                continue
            if "inferences_from_facts" not in card and "inference_from_facts" in card:
                card = dict(card)
                card["inferences_from_facts"] = card["inference_from_facts"]
            if "evidence_gaps" not in card and "evidence_gaps_next_sources" in card:
                card = dict(card)
                card["evidence_gaps"] = card["evidence_gaps_next_sources"]
            for field in ["scheme_name", "public_sources", "old_architecture", "new_architecture", "architecture_delta"]:
                if field in card and field not in payload:
                    payload[field] = card[field]
            if "subsystem_bom_process_map" not in payload:
                for key in ["subsystem_bom_process_map", "bom_process_material_equipment_test_map", "subsystems"]:
                    if key in card:
                        payload["subsystem_bom_process_map"] = card[key]
                        break
            if artifact.get("artifact_type") == "scheme_cards":
                ids = list(out.get("input_artifact_ids") or [])
                if "scheme_card" not in ids:
                    ids.append("scheme_card")
                    out["input_artifact_ids"] = ids
            break
        if payload:
            out["payload"] = payload
        return out

    def _enrich_agent1_routed_handoff(self, handoff: dict[str, Any]) -> dict[str, Any]:
        agent1_intents = {
            "constructive_case_to_citation": ("agent_5_5", "agent_1"),
            "constructive_case_to_bear_case": ("agent_7", "agent_1"),
            "constructive_case_to_alternative_route": ("agent_8", "agent_1"),
            "claims_to_evidence_audit": ("agent_9", "agent_1"),
            "company_cards_to_market_crowding": ("agent_10", "agent_1"),
            "company_cards_to_financial_governance": ("agent_11", "agent_1"),
            "adversarial_review_to_constructive_response": ("agent_11_5", "agent_1"),
            "constructive_response_to_arbiter": ("agent_12", "agent_1"),
            "adversarial_review_to_arbiter": ("agent_12", "agent_1"),
            "arbiter_to_compliance": ("agent_13", "agent_1"),
            "compliance_to_report": ("agent_1", "agent_13"),
        }
        intent = handoff.get("intent")
        if intent not in agent1_intents:
            return handoff
        final_target, orchestrator = agent1_intents[intent]
        if handoff.get("to_agent") != orchestrator:
            return handoff
        out = dict(handoff)
        out["routed_by_agent_1"] = True
        out["original_from_agent"] = out.get("from_agent")
        out["final_target_agent"] = final_target
        out["from_agent"] = orchestrator
        out["to_agent"] = final_target
        return out

    def _artifact_types_satisfied_by_current_adversarial_output(self, handoff: dict[str, Any], output_artifact_types: set[str]) -> set[str]:
        if handoff.get("intent") != "adversarial_review_to_arbiter":
            return set()
        review_types = {"bear_case", "alternative_route", "evidence_audit", "market_crowding", "financial_governance", "constructive_response"}
        # Each stage-4 adversarial agent emits one review artifact and a packet back to the
        # orchestrator. The final report gate still requires the complete review set; this
        # only prevents a single partial adversarial packet from being rejected before its
        # sibling agents have run.
        return review_types if set(output_artifact_types) & review_types else set()

    def _ingest_evidence_from_artifact(self, artifact: dict[str, Any], artifact_path: Path) -> None:
        content = artifact.get("content") if isinstance(artifact.get("content"), dict) else artifact
        sources = []
        for key in ["public_sources", "product_sources", "evidence_used", "sources"]:
            value = content.get(key)
            if isinstance(value, list):
                sources.extend(value)
        for idx, source in enumerate(sources, start=1):
            if isinstance(source, str):
                title = source
                url = source if source.startswith(("http://", "https://", "file://")) else ""
                source_type = ""
                strength = ""
            elif isinstance(source, dict):
                title = str(source.get("title") or source.get("source") or source.get("name") or f"source-{idx}")
                url = str(source.get("url_or_path") or source.get("url") or source.get("path") or "")
                source_type = str(source.get("type") or source.get("source_type") or "")
                strength = str(source.get("strength") or source.get("evidence_grade") or "")
            else:
                continue
            evidence_id = f"SRC-{artifact.get('artifact_id', artifact.get('artifact_type', 'artifact'))}-{idx}"
            snapshot_path = self._snapshot_source(evidence_id, title, url, artifact_path)
            self.store.add_evidence(self.run_id, evidence_id, title, url, source_type, strength, str(artifact_path), snapshot_path)
            self.hooks.emit("after_evidence_ingested", {"evidence_id": evidence_id, "title": title, "url_or_path": url, "snapshot_path": snapshot_path})
        if content.get("artifact_type") == "evidence_ledger" or artifact.get("artifact_type") == "evidence_ledger":
            if "ledger_entries" not in content and "entries" in content:
                content["ledger_entries"] = content["entries"]
            for idx, entry in enumerate(content.get("ledger_entries") or [], start=1):
                if isinstance(entry, dict):
                    ledger_id = f"LEDGER-{artifact.get('artifact_id', 'artifact')}-{idx}"
                    self.store.add_ledger_entry(self.run_id, ledger_id, entry, artifact.get("artifact_id", ""))

    def _snapshot_source(self, evidence_id: str, title: str, url_or_path: str, artifact_path: Path) -> str:
        return self.snapshotter.snapshot(evidence_id, title, url_or_path, artifact_path)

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

    def validate_final_report(self, report_path: Path | None = None) -> dict[str, Any]:
        report_text = report_path.read_text() if report_path and report_path.exists() else None
        self.hooks.emit("before_final_report_gate", {"report_path": str(report_path) if report_path else None})
        result = self.final_gate.validate(self.store.artifact_types(), report_text)
        self.store.audit(self.run_id, "final_report_gate", "final", result.status, "; ".join(result.errors or result.warnings or ["ok"]), {"errors": result.errors, "warnings": result.warnings})
        self.hooks.emit("after_final_report_gate", {"status": result.status, "errors": result.errors, "warnings": result.warnings})
        return {"status": result.status, "errors": result.errors, "warnings": result.warnings, "confidence_cap": result.confidence_cap}

    def compile_report(self) -> Path:
        artifact_rows = [r for r in self.store.artifact_rows() if r["status"] == "accepted"]
        claim_rows = self.store.claim_rows()
        evidence_rows = self.store.evidence_rows()
        ledger_rows = self.store.evidence_ledger_rows()
        self.paths.reports_dir.mkdir(parents=True, exist_ok=True)

        sections = [
            "# Serenity A-share Chokepoint Research Report",
            "",
            "研究分析，不构成投资建议。",
            "",
            f"Run: `{self.run_id}`",
            "",
            "## Accepted artifacts",
        ]
        for row in artifact_rows:
            sections.append(f"- `{row['artifact_id']}` ({row['artifact_type']}, {row['producer_agent']}): `{row['path']}`")
        sections.extend(["", "## Claim trace"])
        for row in claim_rows:
            sections.append(f"- `{row['claim_id']}` [{row['claim_type']}/{row['evidence_grade']}/{row['confidence']}]: {row['claim']}")
        sections.extend(["", "## Evidence ledger"])
        for row in ledger_rows:
            sections.append(f"- `{row['claim_id']}` branch `{row['branch_id']}` source `{row['source_id']}` rank `{row['source_authority_rank']}`: {row['quote_or_table_field']}")
        sections.extend(["", "## Evidence index"])
        for row in evidence_rows:
            sections.append(f"- `{row['evidence_id']}` {row['title']} | {row['url_or_path'] or 'no-url'} | snapshot: `{row['snapshot_path'] or ''}`")
        sections.extend(["", "## Source artifact excerpts", ""])
        for row in artifact_rows:
            path = Path(row["path"])
            text = path.read_text() if path.exists() else "missing artifact file"
            sections.append(f"### {row['artifact_type']} / {row['artifact_id']}")
            sections.append("```yaml")
            sections.append(text[:12000])
            sections.append("```")
            sections.append("")

        md_path = self.paths.reports_dir / "final-report.md"
        md_path.write_text("\n".join(sections))
        html_path = self.paths.reports_dir / "final-report.html"
        html_path.write_text(render_research_report_html(md_path.read_text(), title="Serenity A-share Chokepoint Research Report", run_id=self.run_id))
        claim_csv = self.paths.reports_dir / "claim-trace.csv"
        claim_csv.write_text("claim_id,claim_type,evidence_grade,confidence,confidence_cap,status,source_handoff_id,claim\n" + "\n".join(
            self._csv_row([r["claim_id"], r["claim_type"], r["evidence_grade"], r["confidence"], r["confidence_cap"] or "", r["status"], r["source_handoff_id"] or "", r["claim"]])
            for r in claim_rows
        ))
        evidence_index = self.paths.reports_dir / "evidence-index.md"
        evidence_index.write_text("# Evidence Index\n\n" + "\n".join(
            f"- `{r['evidence_id']}` {r['title']} | {r['url_or_path'] or 'no-url'} | `{r['snapshot_path'] or ''}`"
            for r in evidence_rows
        ))
        ledger_csv = self.paths.reports_dir / "evidence-ledger.csv"
        ledger_csv.write_text("ledger_id,claim_id,branch_id,source_id,source_authority_rank,confidence_before_audit,confidence_after_audit,quote_or_table_field\n" + "\n".join(
            self._csv_row([r["ledger_id"], r["claim_id"], r["branch_id"], r["source_id"], r["source_authority_rank"], r["confidence_before_audit"] or "", r["confidence_after_audit"] or "", r["quote_or_table_field"] or ""])
            for r in ledger_rows
        ))
        self.store.audit(self.run_id, "report", "final-report", "compiled", "compiled markdown/html/csv evidence pack", {"path": str(md_path)})
        return md_path

    def _csv_row(self, values: list[Any]) -> str:
        cells = []
        for value in values:
            text = str(value).replace('"', '""')
            cells.append(f'"{text}"')
        return ",".join(cells)

    def validate_run(self) -> dict[str, Any]:
        status = self.status()
        errors: list[str] = []
        warnings: list[str] = []
        for task in status["tasks"]:
            if task["state"] == "REJECTED" or task["state"] == "FAILED":
                errors.append(f"task {task['task_id']} is {task['state']}")
            if task["state"] == "REPAIR_REQUESTED":
                warnings.append(f"task {task['task_id']} needs repair")
        for row in self.store.handoff_rows():
            if row["status"] == "repair_requested" and self._later_accepted_handoff_satisfies(row):
                continue
            if row["status"] == "repair_requested" and self._stale_premature_handoff_is_satisfied(row):
                continue
            if row["status"] == "rejected":
                errors.append(f"handoff {row['handoff_id']} rejected: {row['reason']}")
            elif row["status"] == "repair_requested":
                warnings.append(f"handoff {row['handoff_id']} needs repair: {row['reason']}")
        for row in self.store.artifact_rows():
            if row["status"] == "repair_requested" and row["artifact_type"] in self.store.artifact_types():
                continue
            if row["status"] == "rejected":
                errors.append(f"artifact {row['artifact_id']} rejected: {row['reason']}")
            elif row["status"] == "repair_requested":
                warnings.append(f"artifact {row['artifact_id']} needs repair: {row['reason']}")
        final = self.final_gate.validate(self.store.artifact_types())
        if "evidence_ledger" in self.store.artifact_types() and not self.store.evidence_ledger_rows():
            warnings.append("evidence_ledger artifact exists but no ledger entries were ingested")
        if not final.ok:
            warnings.extend(final.errors)
        result = {"status": "failed" if errors else ("warning" if warnings else "passed"), "errors": errors, "warnings": warnings, "final_report_gate": final.status}
        self.store.audit(self.run_id, "run_validation", self.run_id, result["status"], "; ".join(errors or warnings or ["ok"]), result)
        return result

    def _stale_premature_handoff_is_satisfied(self, row: Any) -> bool:
        """Ignore stale early route attempts once their downstream artifacts exist.

        During real Codex runs, constructive agents sometimes emit optional
        adversarial-route handoffs too early, before the company_product_card
        exists. If the required downstream artifact later exists and the
        downstream task has been accepted, the old handoff no longer blocks run
        validation.
        """
        intent_to_artifacts = {
            "constructive_case_to_bear_case": {"bear_case"},
            "constructive_case_to_alternative_route": {"alternative_route"},
            "claims_to_evidence_audit": {"evidence_audit"},
            "company_cards_to_market_crowding": {"market_crowding"},
            "company_cards_to_financial_governance": {"financial_governance"},
        }
        required = intent_to_artifacts.get(row["intent"])
        if not required:
            return False
        accepted_types = self.store.artifact_types()
        return required <= accepted_types and "company_product_card" in accepted_types

    def _later_accepted_handoff_satisfies(self, row: Any) -> bool:
        """Ignore stale failed versions when a later accepted packet covers same route/intent."""
        for other in self.store.handoff_rows():
            if other["status"] != "accepted":
                continue
            if other["handoff_id"] == row["handoff_id"]:
                return True
            if other["intent"] == row["intent"] and other["from_agent"] == row["from_agent"] and other["to_agent"] == row["to_agent"]:
                return True
        return False

    def render_dashboard(self) -> Path:
        status = self.status()
        audit_rows = self.store.audit_rows()
        handoff_rows = self.store.handoff_rows()
        artifact_rows = self.store.artifact_rows()
        claim_rows = self.store.claim_rows()
        evidence_rows = self.store.evidence_rows()
        ledger_rows = self.store.evidence_ledger_rows()
        rows = "\n".join(
            f"<tr><td>{t['stage_id']}</td><td>{t['agent_id']}</td><td>{t['state']}</td><td>{'<br>'.join(t['gate_errors'])}</td></tr>"
            for t in status["tasks"]
        )
        audit = "\n".join(
            f"<tr><td>{r['created_at']}</td><td>{r['event_type']}</td><td>{r['subject_id']}</td><td>{r['status']}</td><td>{r['message']}</td></tr>"
            for r in audit_rows
        )
        handoffs = "\n".join(
            f"<tr><td>{r['handoff_id']}</td><td>{r['from_agent']} -> {r['to_agent']}</td><td>{r['intent']}</td><td>{r['status']}</td><td>{r['reason']}</td><td>{r['confidence_cap'] or ''}</td></tr>"
            for r in handoff_rows
        )
        artifacts = "\n".join(
            f"<tr><td>{r['artifact_id']}</td><td>{r['artifact_type']}</td><td>{r['producer_agent']}</td><td>{r['status']}</td><td>{r['reason'] or ''}</td></tr>"
            for r in artifact_rows
        )
        claims = "\n".join(
            f"<tr><td>{r['claim_id']}</td><td>{r['claim']}</td><td>{r['claim_type']}</td><td>{r['evidence_grade']}</td><td>{r['confidence']}</td><td>{r['confidence_cap'] or ''}</td><td>{r['status']}</td></tr>"
            for r in claim_rows
        )
        evidence = "\n".join(
            f"<tr><td>{r['evidence_id']}</td><td>{r['title']}</td><td>{r['source_type'] or ''}</td><td>{r['strength'] or ''}</td><td>{r['url_or_path'] or ''}</td><td>{r['snapshot_path'] or ''}</td></tr>"
            for r in evidence_rows
        )
        ledger = "\n".join(
            f"<tr><td>{r['ledger_id']}</td><td>{r['branch_id']}</td><td>{r['claim_id']}</td><td>{r['source_id']}</td><td>{r['source_authority_rank']}</td><td>{r['quote_or_table_field'] or ''}</td></tr>"
            for r in ledger_rows
        )
        html = f"""<!doctype html><html><head><meta charset='utf-8'><title>Serenity Harness Dashboard</title>
<style>body{{font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%;margin:16px 0}}td,th{{border:1px solid #ddd;padding:8px;vertical-align:top}}th{{background:#f5f5f5}}</style></head><body>
<h1>Serenity Level 3 Harness Dashboard</h1>
<p><strong>Run:</strong> {self.run_id}</p>
<p>研究分析，不构成投资建议。</p>
<h2>Accepted Handoffs</h2><pre>{json.dumps(status['accepted_handoff_intents'], ensure_ascii=False, indent=2)}</pre>
<h2>Accepted Artifact Types</h2><pre>{json.dumps(status['accepted_artifact_types'], ensure_ascii=False, indent=2)}</pre>
<h2>Tasks</h2><table><tr><th>Stage</th><th>Agent</th><th>State</th><th>Gate Errors</th></tr>{rows}</table>
<h2>Handoffs</h2><table><tr><th>ID</th><th>Route</th><th>Intent</th><th>Status</th><th>Reason</th><th>Confidence cap</th></tr>{handoffs}</table>
<h2>Artifacts</h2><table><tr><th>ID</th><th>Type</th><th>Producer</th><th>Status</th><th>Reason</th></tr>{artifacts}</table>
<h2>Claim Ledger</h2><table><tr><th>ID</th><th>Claim</th><th>Type</th><th>Evidence grade</th><th>Confidence</th><th>Cap</th><th>Status</th></tr>{claims}</table>
<h2>Evidence Ledger</h2><table><tr><th>ID</th><th>Branch</th><th>Claim</th><th>Source</th><th>Rank</th><th>Quote/Table field</th></tr>{ledger}</table>
<h2>Evidence Store</h2><table><tr><th>ID</th><th>Title</th><th>Type</th><th>Strength</th><th>URL/path</th><th>Snapshot</th></tr>{evidence}</table>
<h2>Audit</h2><table><tr><th>Time</th><th>Type</th><th>Subject</th><th>Status</th><th>Message</th></tr>{audit}</table>
</body></html>"""
        path = self.paths.run_dir / "dashboard.html"
        path.write_text(html)
        return path
