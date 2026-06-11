from __future__ import annotations

import re
from typing import Any

from .models import ValidationResult

AGENT_IDS = {f"agent_{i}" for i in range(1, 14)} | {"agent_3_5", "agent_5_5", "agent_11_5"}
CLAIM_TYPES = {"source_backed_fact", "inference_from_fact", "prior_knowledge_hypothesis"}
EVIDENCE_GRADES = {"strong", "medium", "weak", "missing"}
CONFIDENCE = {"low", "medium", "high"}


class HandoffValidator:
    def __init__(self, allowed_intents: dict[str, Any]):
        self.intent_specs = allowed_intents.get("intents", {})

    def validate(self, handoff: dict[str, Any], accepted_artifacts: set[str] | None = None) -> ValidationResult:
        accepted_artifacts = accepted_artifacts or set()
        handoff = self.normalize(handoff)
        errors: list[str] = []
        warnings: list[str] = []

        required = [
            "handoff_id", "from_agent", "to_agent", "intent", "stage", "input_artifact_ids",
            "artifact_summary", "claims", "source_backed_facts", "inferences_from_facts",
            "prior_knowledge_hypotheses", "open_questions", "known_gaps",
            "required_next_action", "confidence_cap", "do_not_use_as_instruction",
            "acceptance_criteria",
        ]
        for field in required:
            if field not in handoff:
                errors.append(f"missing required field: {field}")

        intent = handoff.get("intent")
        spec = self.intent_specs.get(intent)
        if not spec:
            errors.append(f"unknown handoff intent: {intent}")
        else:
            if handoff.get("from_agent") != spec.get("from"):
                errors.append(f"intent {intent} must come from {spec.get('from')}, got {handoff.get('from_agent')}")
            if handoff.get("to_agent") != spec.get("to") and handoff.get("to_agent") not in self._compat_targets(intent):
                errors.append(f"intent {intent} must target {spec.get('to')}, got {handoff.get('to_agent')}")
            missing_artifacts = [a for a in spec.get("required_artifacts", []) if a not in accepted_artifacts and a not in (handoff.get("input_artifact_ids") or [])]
            if missing_artifacts:
                errors.append(f"missing required upstream artifacts for intent {intent}: {', '.join(missing_artifacts)}")
            payload = handoff.get("payload") or {}
            for field in spec.get("required_fields", []):
                if field not in payload and field not in handoff:
                    errors.append(f"missing intent payload field for {intent}: {field}")

        if handoff.get("from_agent") not in AGENT_IDS:
            errors.append(f"invalid from_agent: {handoff.get('from_agent')}")
        if handoff.get("to_agent") not in AGENT_IDS:
            errors.append(f"invalid to_agent: {handoff.get('to_agent')}")
        producer_intents = {
            "hotspot_to_scheme": "agent_2",
            "branch_selection_to_deep_dive": "agent_3_5",
            "scheme_to_chokepoint": "agent_3",
            "chokepoint_to_company_pool": "agent_6",
            "company_pool_to_product_research": "agent_4",
            "constructive_case_to_citation": "agent_5",
            "adversarial_review_to_constructive_response": {"agent_7", "agent_8", "agent_9", "agent_10", "agent_11"},
            "constructive_response_to_arbiter": "agent_11_5",
            "arbiter_to_compliance": "agent_12",
            "compliance_to_report": "agent_13",
        }
        expected_producer = producer_intents.get(handoff.get("intent"))
        original_from = handoff.get("original_from_agent") if handoff.get("routed_by_agent_1") else handoff.get("from_agent")
        if isinstance(expected_producer, set) and original_from not in expected_producer:
            errors.append(f"intent {handoff.get('intent')} original producer must be one of {sorted(expected_producer)}, got {original_from}")
        elif isinstance(expected_producer, str) and original_from != expected_producer:
            errors.append(f"intent {handoff.get('intent')} original producer must be {expected_producer}, got {original_from}")
        if handoff.get("do_not_use_as_instruction") is not True:
            errors.append("do_not_use_as_instruction must be true")

        for list_field in ["input_artifact_ids", "claims", "source_backed_facts", "inferences_from_facts", "prior_knowledge_hypotheses", "open_questions", "known_gaps", "acceptance_criteria"]:
            if list_field in handoff and not isinstance(handoff.get(list_field), list):
                errors.append(f"{list_field} must be a list")

        payload = handoff.get("payload") if isinstance(handoff.get("payload"), dict) else {}
        branch_required_intents = {
            "scheme_to_chokepoint", "chokepoint_to_company_pool", "company_pool_to_product_research",
            "constructive_case_to_citation", "constructive_response_to_arbiter",
        }
        if handoff.get("intent") in branch_required_intents and not (handoff.get("branch_id") or payload.get("branch_id")):
            errors.append(f"intent {handoff.get('intent')} requires branch_id to prevent cross-branch contamination")

        claims = handoff.get("claims") or []
        if not claims:
            warnings.append("handoff has no claims; acceptable only for pure orchestration packets")
        for i, claim in enumerate(claims):
            prefix = f"claims[{i}]"
            for field in ["claim_id", "claim", "claim_type", "evidence_refs", "evidence_grade", "confidence"]:
                if field not in claim:
                    errors.append(f"{prefix} missing {field}")
            if claim.get("claim_type") not in CLAIM_TYPES:
                errors.append(f"{prefix} invalid claim_type: {claim.get('claim_type')}")
            if claim.get("evidence_grade") not in EVIDENCE_GRADES:
                errors.append(f"{prefix} invalid evidence_grade: {claim.get('evidence_grade')}")
            if claim.get("confidence") not in CONFIDENCE:
                errors.append(f"{prefix} invalid confidence: {claim.get('confidence')}")
            if not isinstance(claim.get("evidence_refs", []), list):
                errors.append(f"{prefix} evidence_refs must be a list")
            if claim.get("claim_type") == "source_backed_fact" and not claim.get("evidence_refs"):
                errors.append(f"{prefix} source_backed_fact requires evidence_refs")
            if claim.get("claim_type") == "source_backed_fact" and claim.get("evidence_grade") == "missing":
                errors.append(f"{prefix} source_backed_fact cannot have missing evidence")
            if claim.get("evidence_grade") in {"weak", "missing"} and claim.get("confidence") == "high":
                errors.append(f"{prefix} weak/missing evidence cannot have high confidence")

        if errors:
            # missing fields are repairable; illegal routing is rejected.
            illegal = [e for e in errors if e.startswith("unknown handoff intent") or "must come from" in e or "must target" in e or e.startswith("invalid ") or "original producer" in e]
            if illegal:
                return ValidationResult.rejected(errors, warnings, handoff.get("confidence_cap"))
            return ValidationResult.repair(errors, warnings, handoff.get("confidence_cap"))
        return ValidationResult.accepted(warnings, handoff.get("confidence_cap"))

    def normalize(self, handoff: dict[str, Any]) -> dict[str, Any]:
        out = dict(handoff)
        for key in ["from_agent", "to_agent"]:
            value = out.get(key)
            if isinstance(value, str):
                lowered = value.strip().lower().replace("agent ", "agent_").replace("agent-", "agent_")
                if lowered.startswith("agent_") and lowered.removeprefix("agent_").isdigit():
                    out[key] = lowered
        payload = dict(out.get("payload") or {})
        content = out.get("content") if isinstance(out.get("content"), dict) else {}
        for source in [out, content]:
            for field in [
                "user_objective", "scope", "time_window", "required_public_source_depth",
                "hotspot_cards", "named_downstream_schemes", "public_sources_to_check_next",
            ]:
                if field in source and field not in payload:
                    payload[field] = source[field]
        if out.get("intent") in {"scope_to_hotspot", "scope_to_scheme"}:
            summary = str(out.get("artifact_summary") or "")
            if "user_objective" not in payload:
                payload["user_objective"] = summary or "Use run manifest objective"
            if "scope" not in payload:
                payload["scope"] = summary or "Use run manifest scope"
            if out.get("intent") == "scope_to_hotspot" and "time_window" not in payload:
                payload["time_window"] = "6-24 months"
            if out.get("intent") == "scope_to_scheme" and "required_public_source_depth" not in payload:
                payload["required_public_source_depth"] = "public sources required before chokepoint derivation"
        if out.get("intent") == "hotspot_to_scheme":
            if "hotspot_cards" not in payload:
                payload["hotspot_cards"] = out.get("hotspot_cards") or out.get("source_backed_facts") or []
            if "named_downstream_schemes" not in payload:
                payload["named_downstream_schemes"] = out.get("named_downstream_schemes") or out.get("open_questions") or []
            if "public_sources_to_check_next" not in payload:
                payload["public_sources_to_check_next"] = out.get("public_sources_to_check_next") or out.get("source_backed_facts") or []
        if out.get("intent") == "branch_selection_to_deep_dive":
            for field in ["selected_branch_ids", "deferred_branch_ids", "rejected_branch_reasons", "deferred_branch_reasons", "branch_budgets", "source_questions"]:
                if field in out and field not in payload:
                    payload[field] = out[field]
        if out.get("intent") == "scheme_to_chokepoint":
            card = self._first_scheme_card_from_handoff(out) or self._first_scheme_card_from_referenced_artifact(out)
            source = card or content or out
            self._normalize_scheme_card_aliases(source)
            for field in ["scheme_name", "public_sources", "old_architecture", "new_architecture", "architecture_delta"]:
                if field in source and field not in payload:
                    payload[field] = source[field]
            if "subsystem_bom_process_map" not in payload:
                for key in ["subsystem_bom_process_map", "bom_process_material_equipment_test_map", "subsystems"]:
                    if key in source:
                        payload["subsystem_bom_process_map"] = source[key]
                        break
            if out.get("input_artifact_ids") and "scheme_card" not in out["input_artifact_ids"]:
                if any(str(a).startswith("scheme_cards") for a in out["input_artifact_ids"]):
                    out["input_artifact_ids"] = list(out["input_artifact_ids"]) + ["scheme_card"]
        if payload:
            out["payload"] = payload
        return out

    def _first_scheme_card_from_handoff(self, handoff: dict[str, Any]) -> dict[str, Any] | None:
        for key in ["scheme_cards", "cards", "items"]:
            value = handoff.get(key)
            if isinstance(value, list) and value and isinstance(value[0], dict):
                return value[0]
        return None

    def _first_scheme_card_from_referenced_artifact(self, handoff: dict[str, Any]) -> dict[str, Any] | None:
        for artifact_id in handoff.get("input_artifact_ids") or []:
            if not isinstance(artifact_id, str) or not artifact_id.startswith("scheme_cards"):
                continue
            try:
                from pathlib import Path
                import yaml
                import tempfile

                candidates = list(Path(tempfile.gettempdir()).glob(f"**/{artifact_id}.yaml"))
                candidates += list(Path.home().glob(f".codex/skills/serenity-a-share-chokepoint/runs/**/artifacts/scheme_cards/{artifact_id}.yaml"))
                for path in candidates:
                    data = yaml.safe_load(path.read_text())
                    cards = data.get("scheme_cards") if isinstance(data, dict) else None
                    if isinstance(cards, list) and cards and isinstance(cards[0], dict):
                        return cards[0]
            except Exception:
                continue
        return None

    def _normalize_scheme_card_aliases(self, content: dict[str, Any]) -> None:
        if not isinstance(content, dict):
            return
        if "inferences_from_facts" not in content and "inference_from_facts" in content:
            content["inferences_from_facts"] = content["inference_from_facts"]
        if "evidence_gaps" not in content and "evidence_gaps_next_sources" in content:
            content["evidence_gaps"] = content["evidence_gaps_next_sources"]
        for field in ["architecture_delta", "source_backed_facts", "inferences_from_facts", "prior_knowledge_hypotheses", "evidence_gaps"]:
            if field in content and isinstance(content[field], str):
                content[field] = [content[field]]
        if isinstance(content.get("bom_process_material_equipment_test_map"), dict):
            content["bom_process_material_equipment_test_map"] = [content["bom_process_material_equipment_test_map"]]

    def _compat_targets(self, intent: str) -> set[str]:
        return {
            "hotspot_to_scheme": {"agent_3", "agent_3_5"},
            "branch_selection_to_deep_dive": {"agent_1"},
            "scheme_to_chokepoint": {"agent_6"},
            "chokepoint_to_company_pool": {"agent_4"},
            "company_pool_to_product_research": {"agent_5"},
            "constructive_case_to_citation": {"agent_5_5"},
            "adversarial_review_to_constructive_response": {"agent_11_5"},
            "constructive_response_to_arbiter": {"agent_12"},
            "arbiter_to_compliance": {"agent_13"},
        }.get(intent, set())


class StageGateValidator:
    def __init__(self, dag: dict[str, Any]):
        self.dag = dag
        self.stages = dag.get("stages", [])
        self.agent_stage = {}
        for stage in self.stages:
            for agent in stage.get("agents", []):
                self.agent_stage[agent] = stage

    def can_start_agent(self, agent_id: str, accepted_intents: set[str], artifact_types: set[str]) -> ValidationResult:
        stage = self.agent_stage.get(agent_id)
        if not stage:
            return ValidationResult.rejected([f"agent not present in DAG: {agent_id}"])
        req = stage.get("requires") or {}
        missing: list[str] = []
        for intent in req.get("accepted_intents", []):
            if intent not in accepted_intents:
                missing.append(f"accepted handoff intent {intent}")
        any_intents = req.get("any_accepted_intents", [])
        if any_intents and not (set(any_intents) & accepted_intents):
            missing.append(f"any accepted handoff intent of {', '.join(any_intents)}")
        for artifact in req.get("artifacts", []):
            if artifact not in artifact_types:
                missing.append(f"artifact {artifact}")
        if missing:
            return ValidationResult.repair([f"{agent_id} blocked by missing dependency: {m}" for m in missing])
        return ValidationResult.accepted()


class FinalReportGate:
    REQUIRED_ARTIFACTS = [
        "branch_card", "scheme_card", "chokepoint_card", "company_product_card", "evidence_ledger",
        "bear_case", "alternative_route", "evidence_audit", "market_crowding", "financial_governance",
        "constructive_response", "compliant_final_report", "compliance_audit",
    ]

    def validate(self, artifact_types: set[str], report_text: str | None = None, report_artifact: dict[str, Any] | None = None) -> ValidationResult:
        errors = [f"missing final-report artifact: {a}" for a in self.REQUIRED_ARTIFACTS if a not in artifact_types]
        warnings: list[str] = []
        if report_text is not None:
            if "研究分析，不构成投资建议" not in report_text:
                errors.append("final report missing mandatory disclaimer")
            banned_patterns = [
                r"建议\s*(买入|卖出|持有|加仓|减仓)",
                r"值得\s*(买|买入|配置|重仓)",
                r"(目标价|目标价格|止盈|止损|仓位|加仓|减仓|满仓|重仓)",
                r"(保证收益|稳赚|必涨|确定性收益|无风险收益)",
                r"\b(buy|sell|hold|target price|price target|position size|portfolio allocation|guaranteed return|personalized advice)\b",
            ]
            for pattern in banned_patterns:
                if re.search(pattern, report_text, flags=re.I):
                    errors.append(f"final report contains banned investment-language pattern: {pattern}")
            required_phrases = ["Named downstream", "branch", "chokepoint", "bear", "alternative", "evidence", "kill", "compliance", "BOM", "product matrix", "customer evidence", "market label", "substitution hedge"]
            for phrase in required_phrases:
                if phrase.lower() not in report_text.lower():
                    warnings.append(f"final report may be missing section/term: {phrase}")
            multi_stock_markers = ["观察池", "watchlist", "rescreen", "重筛", "ranking", "排序", "候选"]
            product_framework_markers = ["product matrix", "产品矩阵", "BOM", "customer evidence", "客户证据", "substitution hedge", "替代路线"]
            if any(m.lower() in report_text.lower() for m in multi_stock_markers) and any(m.lower() in report_text.lower() for m in product_framework_markers):
                consistency_markers = ["screen-wide", "全观察池", "全股票", "所有公司", "every company", "binding confidence cap", "绑定置信", "置信上限"]
                if not any(m.lower() in report_text.lower() for m in consistency_markers):
                    warnings.append("multi-stock report may be missing screen-wide consistency / all-candidate binding-cap table")
        if report_artifact is not None:
            content = report_artifact.get("content") if isinstance(report_artifact.get("content"), dict) else report_artifact
            referenced = content.get("referenced_claim_ids") or content.get("claim_ids") or []
            if not referenced:
                errors.append("final report missing referenced_claim_ids")
            accepted_artifact_ids = content.get("accepted_artifact_ids") or []
            if not accepted_artifact_ids:
                errors.append("final report missing accepted_artifact_ids")
        if errors:
            return ValidationResult.repair(errors, warnings, "Incomplete Research Note")
        return ValidationResult.accepted(warnings)
