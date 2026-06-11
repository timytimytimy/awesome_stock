from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Iterable

from .io_utils import now_iso, read_yaml, write_yaml
from .models import Paths


class Store:
    def __init__(self, paths: Paths):
        self.paths = paths
        self.paths.ensure()
        self.conn = sqlite3.connect(self.paths.db_path)
        self.conn.row_factory = sqlite3.Row
        self.init_schema()

    def init_schema(self) -> None:
        self.conn.executescript(
            """
            create table if not exists runs (
                run_id text primary key,
                mode text,
                topology text,
                scope text,
                created_at text
            );
            create table if not exists tasks (
                task_id text primary key,
                run_id text,
                agent_id text,
                stage_id text,
                state text,
                input_intent text,
                prompt_path text,
                output_path text,
                created_at text,
                updated_at text
            );
            create table if not exists handoffs (
                handoff_id text primary key,
                run_id text,
                from_agent text,
                to_agent text,
                intent text,
                status text,
                path text,
                reason text,
                confidence_cap text,
                created_at text
            );
            create table if not exists artifacts (
                artifact_id text primary key,
                run_id text,
                artifact_type text,
                producer_agent text,
                path text,
                status text,
                reason text,
                created_at text
            );
            create table if not exists claims (
                claim_id text primary key,
                run_id text,
                claim text,
                claim_type text,
                evidence_grade text,
                confidence text,
                confidence_cap text,
                status text,
                source_handoff_id text,
                evidence_refs_json text,
                created_at text
            );
            create table if not exists evidence (
                evidence_id text primary key,
                run_id text,
                title text,
                url_or_path text,
                source_type text,
                strength text,
                path text,
                snapshot_path text,
                created_at text
            );
            create table if not exists evidence_ledger (
                ledger_id text primary key,
                run_id text,
                claim_id text,
                branch_id text,
                claim_text text,
                claim_type text,
                source_id text,
                source_authority_rank text,
                quote_or_table_field text,
                url_or_path text,
                retrieved_at text,
                supports_json text,
                confidence_before_audit text,
                confidence_after_audit text,
                status text,
                artifact_id text,
                created_at text
            );
            create table if not exists audit_events (
                id integer primary key autoincrement,
                run_id text,
                event_type text,
                subject_id text,
                status text,
                message text,
                details_json text,
                created_at text
            );
            """
        )
        self.conn.commit()
        self._migrate_schema()

    def _migrate_schema(self) -> None:
        tables = {
            "artifacts": {"reason": "text"},
            "claims": {"evidence_refs_json": "text"},
            "evidence": {"snapshot_path": "text"},
        }
        for table, cols in tables.items():
            existing = {row["name"] for row in self.conn.execute(f"pragma table_info({table})")}
            for col, typ in cols.items():
                if col not in existing:
                    self.conn.execute(f"alter table {table} add column {col} {typ}")
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def create_run(self, run_id: str, mode: str, topology: str, scope: str) -> None:
        self.conn.execute(
            "insert or replace into runs(run_id, mode, topology, scope, created_at) values(?,?,?,?,?)",
            (run_id, mode, topology, scope, now_iso()),
        )
        self.conn.commit()

    def add_task(self, task_id: str, run_id: str, agent_id: str, stage_id: str, state: str = "BLOCKED", input_intent: str | None = None) -> None:
        ts = now_iso()
        self.conn.execute(
            "insert or replace into tasks(task_id, run_id, agent_id, stage_id, state, input_intent, created_at, updated_at) values(?,?,?,?,?,?,?,?)",
            (task_id, run_id, agent_id, stage_id, state, input_intent, ts, ts),
        )
        self.conn.commit()

    def set_task_state(self, task_id: str, state: str, output_path: str | None = None, prompt_path: str | None = None) -> None:
        current = self.conn.execute("select output_path, prompt_path from tasks where task_id=?", (task_id,)).fetchone()
        if current is None:
            return
        self.conn.execute(
            "update tasks set state=?, output_path=?, prompt_path=?, updated_at=? where task_id=?",
            (state, output_path or current["output_path"], prompt_path or current["prompt_path"], now_iso(), task_id),
        )
        self.conn.commit()

    def reset_task_for_retry(self, task_id: str, state: str = "READY", clear_output: bool = False) -> None:
        current = self.conn.execute("select output_path, prompt_path from tasks where task_id=?", (task_id,)).fetchone()
        if current is None:
            raise ValueError(f"unknown task_id: {task_id}")
        self.conn.execute(
            "update tasks set state=?, output_path=?, updated_at=? where task_id=?",
            (state, None if clear_output else current["output_path"], now_iso(), task_id),
        )
        self.conn.commit()

    def tasks(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("select * from tasks order by stage_id, agent_id"))

    def task(self, task_id: str) -> sqlite3.Row | None:
        return self.conn.execute("select * from tasks where task_id=?", (task_id,)).fetchone()

    def accepted_handoff_intents(self) -> set[str]:
        rows = self.conn.execute("select intent from handoffs where status='accepted'").fetchall()
        return {r["intent"] for r in rows}

    def artifact_types(self) -> set[str]:
        rows = self.conn.execute("select artifact_type from artifacts where status='accepted'").fetchall()
        artifact_types = {r["artifact_type"] for r in rows}
        if "scheme_cards" in artifact_types:
            artifact_types.add("scheme_card")
        if "hotspot_cards" in artifact_types:
            artifact_types.add("hotspot_card")
        if "chokepoint_cards" in artifact_types:
            artifact_types.add("chokepoint_card")
        if "compliance_audit" in artifact_types and "final_report" in artifact_types and self._has_passing_compliance_audit():
            artifact_types.add("compliant_final_report")
        return artifact_types

    def _has_passing_compliance_audit(self) -> bool:
        rows = self.conn.execute("select path from artifacts where status='accepted' and artifact_type='compliance_audit'").fetchall()
        for row in rows:
            try:
                data = read_yaml(Path(row["path"]))
            except Exception:
                continue
            content = data.get("content") if isinstance(data, dict) and isinstance(data.get("content"), dict) else data
            if not isinstance(content, dict):
                continue
            checks = content.get("investment_boundary_checks") or {}
            required = ["disclaimer_present", "no_buy_sell_hold_advice", "no_target_price", "no_position_sizing", "no_guaranteed_return", "kol_not_used_as_evidence"]
            if content.get("compliance_status") == "pass" and not content.get("banned_language_found") and not content.get("required_edits") and all(checks.get(k) is True for k in required):
                return True
        return False

    def add_handoff(self, run_id: str, handoff: dict[str, Any], status: str, path: Path, reason: str = "", confidence_cap: str | None = None) -> None:
        self.conn.execute(
            "insert or replace into handoffs(handoff_id, run_id, from_agent, to_agent, intent, status, path, reason, confidence_cap, created_at) values(?,?,?,?,?,?,?,?,?,?)",
            (
                handoff.get("handoff_id"), run_id, handoff.get("from_agent"), handoff.get("to_agent"),
                handoff.get("intent"), status, str(path), reason, confidence_cap or handoff.get("confidence_cap"), now_iso(),
            ),
        )
        self.conn.commit()

    def add_artifact(self, run_id: str, artifact_id: str, artifact_type: str, producer_agent: str, path: Path, status: str = "accepted", reason: str = "") -> None:
        self.conn.execute(
            "insert or replace into artifacts(artifact_id, run_id, artifact_type, producer_agent, path, status, reason, created_at) values(?,?,?,?,?,?,?,?)",
            (artifact_id, run_id, artifact_type, producer_agent, str(path), status, reason, now_iso()),
        )
        self.conn.commit()

    def add_claims_from_handoff(self, run_id: str, handoff: dict[str, Any], status: str) -> None:
        for claim in handoff.get("claims") or []:
            cid = claim.get("claim_id")
            if not cid:
                continue
            self.conn.execute(
                "insert or replace into claims(claim_id, run_id, claim, claim_type, evidence_grade, confidence, confidence_cap, status, source_handoff_id, evidence_refs_json, created_at) values(?,?,?,?,?,?,?,?,?,?,?)",
                (
                    cid, run_id, claim.get("claim"), claim.get("claim_type"), claim.get("evidence_grade"),
                    claim.get("confidence"), handoff.get("confidence_cap"), status, handoff.get("handoff_id"),
                    json.dumps(claim.get("evidence_refs") or [], ensure_ascii=False), now_iso(),
                ),
            )
        self.conn.commit()

    def add_evidence(self, run_id: str, evidence_id: str, title: str, url_or_path: str = "", source_type: str = "", strength: str = "", path: str = "", snapshot_path: str = "") -> None:
        self.conn.execute(
            "insert or replace into evidence(evidence_id, run_id, title, url_or_path, source_type, strength, path, snapshot_path, created_at) values(?,?,?,?,?,?,?,?,?)",
            (evidence_id, run_id, title, url_or_path, source_type, strength, path, snapshot_path, now_iso()),
        )
        self.conn.commit()

    def handoff_rows(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("select * from handoffs order by created_at, handoff_id"))

    def artifact_rows(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("select * from artifacts order by created_at, artifact_id"))

    def claim_rows(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("select * from claims order by created_at, claim_id"))

    def evidence_rows(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("select * from evidence order by created_at, evidence_id"))

    def add_ledger_entry(self, run_id: str, ledger_id: str, entry: dict[str, Any], artifact_id: str, status: str = "accepted") -> None:
        self.conn.execute(
            "insert or replace into evidence_ledger(ledger_id, run_id, claim_id, branch_id, claim_text, claim_type, source_id, source_authority_rank, quote_or_table_field, url_or_path, retrieved_at, supports_json, confidence_before_audit, confidence_after_audit, status, artifact_id, created_at) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                ledger_id, run_id, entry.get("claim_id"), entry.get("branch_id"), entry.get("claim_text"), entry.get("claim_type"),
                entry.get("source_id"), entry.get("source_authority_rank"), entry.get("quote_or_table_field"), entry.get("url_or_path"),
                entry.get("retrieved_at"), json.dumps(entry.get("supports") or [], ensure_ascii=False), entry.get("confidence_before_audit"),
                entry.get("confidence_after_audit"), status, artifact_id, now_iso(),
            ),
        )
        self.conn.commit()

    def evidence_ledger_rows(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("select * from evidence_ledger order by created_at, ledger_id"))

    def audit(self, run_id: str, event_type: str, subject_id: str, status: str, message: str, details: dict[str, Any] | None = None) -> None:
        self.conn.execute(
            "insert into audit_events(run_id, event_type, subject_id, status, message, details_json, created_at) values(?,?,?,?,?,?,?)",
            (run_id, event_type, subject_id, status, message, json.dumps(details or {}, ensure_ascii=False), now_iso()),
        )
        self.conn.commit()

    def audit_rows(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("select * from audit_events order by id"))
